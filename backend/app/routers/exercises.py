from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Exercise, Submission, TestCase, User
from app.schemas import (
    AIFeedbackIn, AIFeedbackOut, RunIn, RunOut, SubmissionHistoryItem, SubmissionOut, SubmitIn, TestResultOut,
)
from app.services import progress_tracking as pt
from app.services.code_execution import ExecutionServiceError, RuntimeUnavailable, execute
from app.services.evaluation import CaseSpec, evaluate
from app.services.ai_tutor import AITutorUnavailable, generate_feedback
from app.utils.ratelimit import run_limiter

router = APIRouter(prefix="/api/exercises", tags=["exercises"])


def exercise_payload(db: Session, user_id: int, ex: Exercise) -> dict:
    """Student-facing view. Hidden test cases are reduced to a count; their data never leaves the server."""
    samples = [
        {"input": t.input_data, "expected_output": t.expected_output} for t in ex.test_cases if not t.is_hidden
    ]
    hidden = sum(1 for t in ex.test_cases if t.is_hidden)
    stats = db.execute(
        select(func.count(Submission.id), func.max(Submission.score)).where(
            Submission.user_id == user_id, Submission.exercise_id == ex.id
        )
    ).one()
    passed = db.scalar(
        select(func.count(Submission.id)).where(
            Submission.user_id == user_id, Submission.exercise_id == ex.id, Submission.status == "passed"
        )
    ) or 0
    return {
        "id": ex.id, "lesson_id": ex.lesson_id, "title": ex.title, "kind": ex.kind,
        "description": ex.description, "instructions": ex.instructions, "starter_code": ex.starter_code,
        "difficulty": ex.difficulty, "time_limit": float(ex.time_limit), "memory_limit": ex.memory_limit,
        "passing_score": ex.passing_score, "is_mandatory": ex.is_mandatory,
        "sample_tests": samples, "hidden_test_count": hidden,
        "passed": passed > 0, "best_score": int(stats[1] or 0), "attempts": int(stats[0] or 0),
    }


def _load_accessible_exercise(db: Session, user: User, exercise_id: int) -> Exercise:
    ex = db.get(Exercise, exercise_id)
    # Same 404 for "missing" and "locked/unpublished" so locked content isn't enumerable
    if not ex or not pt.lesson_is_accessible(db, user.id, ex.lesson):
        raise HTTPException(status_code=404, detail="Exercise not found")
    return ex


@router.get("/{exercise_id}")
def get_exercise(exercise_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return exercise_payload(db, user.id, _load_accessible_exercise(db, user, exercise_id))


@router.post("/{exercise_id}/run", response_model=RunOut, dependencies=[Depends(run_limiter)])
def run_code(exercise_id: int, data: RunIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Free-form run in the sandbox using the student's own stdin. Not graded, not stored."""
    ex = _load_accessible_exercise(db, user, exercise_id)
    lang = ex.lesson.course.language
    try:
        res = execute(lang.runtime_identifier, data.source_code, data.stdin, float(ex.time_limit), ex.memory_limit)
    except RuntimeUnavailable:
        raise HTTPException(status_code=503, detail=f"{lang.name} is not available on this server yet. Ask the administrator to enable it.")
    except ExecutionServiceError:
        raise HTTPException(status_code=503, detail="Code execution is temporarily unavailable. Please try again shortly.")
    return RunOut(
        status=res.status, stdout=res.stdout, stderr=res.stderr, compile_output=res.compile_output,
        time=res.time, memory=res.memory,
    )


@router.post("/{exercise_id}/submit", response_model=SubmissionOut, dependencies=[Depends(run_limiter)])
def submit(exercise_id: int, data: SubmitIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ex = _load_accessible_exercise(db, user, exercise_id)
    lang = ex.lesson.course.language
    cases = [CaseSpec(t.input_data, t.expected_output, t.is_hidden, t.points) for t in ex.test_cases]
    if not cases:
        raise HTTPException(status_code=409, detail="This exercise has no test cases yet")
    try:
        ev = evaluate(
            lang.runtime_identifier, data.source_code, cases, ex.passing_score, float(ex.time_limit), ex.memory_limit
        )
    except RuntimeUnavailable:
        raise HTTPException(status_code=503, detail=f"{lang.name} is not available on this server yet. Ask the administrator to enable it.")
    except ExecutionServiceError:
        raise HTTPException(status_code=503, detail="Code execution is temporarily unavailable. Please try again shortly.")

    sub = Submission(
        user_id=user.id, exercise_id=ex.id, source_code=data.source_code, language=lang.name,
        status=ev.status, score=ev.score, passed_tests=ev.passed_tests, total_tests=ev.total_tests,
    )
    db.add(sub)
    db.flush()
    pt.ensure_lesson_started(db, user.id, ex.lesson)
    db.flush()  # make new progress rows visible to later lookups
    pt.log_activity(
        db, user.id, "submission",
        f"{'Passed' if ev.status == 'passed' else 'Attempted'} exercise: {ex.title} ({ev.score}%)",
    )
    lesson_completed = False
    if ev.status == "passed":
        lesson_completed = pt.complete_lesson(db, user.id, ex.lesson)
        db.flush()  # so refresh_course_progress doesn't insert the same row again
    pt.refresh_course_progress(db, user.id, ex.lesson.course)
    db.commit()
    db.refresh(sub)

    return SubmissionOut(
        id=sub.id, status=ev.status, score=ev.score, passed_tests=ev.passed_tests, total_tests=ev.total_tests,
        passing_score=ex.passing_score, exercise_passed=ev.status == "passed", message=ev.message,
        compile_output=ev.compile_output, error_output=ev.error_output,
        results=[
            TestResultOut(
                index=r.index, hidden=r.hidden, passed=r.passed, status=r.status,
                input=r.input, expected=r.expected, actual=r.actual,
            )
            for r in ev.results
        ],
        lesson_completed=lesson_completed, submitted_at=sub.submitted_at,
    )


@router.post("/{exercise_id}/ai-feedback", response_model=AIFeedbackOut, dependencies=[Depends(run_limiter)])
def ai_feedback(
    exercise_id: int,
    data: AIFeedbackIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate teaching feedback for the caller's own graded submission."""
    ex = _load_accessible_exercise(db, user, exercise_id)
    sub = db.get(Submission, data.submission_id)
    if not sub or sub.user_id != user.id or sub.exercise_id != ex.id:
        raise HTTPException(status_code=404, detail="Submission not found")

    # Only public sample tests are shared with the tutor; hidden test data is excluded.
    visible_samples = db.scalars(
        select(TestCase).where(TestCase.exercise_id == ex.id, TestCase.is_hidden.is_(False))
        .order_by(TestCase.id).limit(4)
    ).all()
    sample_context = [
        {"sample": index, "input": case.input_data[:1000], "expected": case.expected_output[:1000]}
        for index, case in enumerate(visible_samples, start=1)
    ]

    try:
        feedback = generate_feedback(
            language=ex.lesson.course.language.name,
            exercise_title=ex.title,
            description=ex.description,
            instructions=ex.instructions,
            source_code=sub.source_code,
            status=sub.status,
            score=int(sub.score),
            passed_tests=sub.passed_tests,
            total_tests=sub.total_tests,
            compile_output="",
            error_output="",
            visible_failures=sample_context,
        )
    except AITutorUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return AIFeedbackOut(feedback=feedback)


@router.get("/submissions/{submission_id}/code")
def my_submission_code(submission_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub or sub.user_id != user.id:
        raise HTTPException(status_code=404, detail="Submission not found")
    return {"id": sub.id, "source_code": sub.source_code}