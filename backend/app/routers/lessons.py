from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Lesson, User
from app.routers.exercises import exercise_payload
from app.schemas import LanguageOut
from app.services import progress_tracking as pt

router = APIRouter(prefix="/api/lessons", tags=["lessons"])


def _accessible_lesson(db: Session, user: User, lesson_id: int) -> Lesson:
    lesson = db.get(Lesson, lesson_id)
    if not lesson or not pt.lesson_is_accessible(db, user.id, lesson):
        # Same response for missing, unpublished and locked lessons
        raise HTTPException(status_code=404, detail="Lesson not found or not unlocked yet")
    return lesson


@router.get("/{lesson_id}")
def get_lesson(lesson_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lesson = _accessible_lesson(db, user, lesson_id)
    pt.ensure_lesson_started(db, user.id, lesson)  # "started" only; completion needs the activities
    db.commit()
    course = lesson.course
    ordered = pt.published_lessons(course)
    idx = next(i for i, l in enumerate(ordered) if l.id == lesson.id)
    statuses = pt.lesson_status_map(db, user.id, course)
    return {
        "id": lesson.id, "course_id": course.id,
        "course_title": course.title, "level": course.level,
        "language": LanguageOut.model_validate(course.language).model_dump(),
        "title": lesson.title, "topic": lesson.topic, "content": lesson.content,
        "learning_objectives": [x for x in lesson.learning_objectives.split("\n") if x.strip()],
        "syntax_example": lesson.syntax_example, "code_example": lesson.code_example,
        "expected_output": lesson.expected_output, "code_explanation": lesson.code_explanation,
        "lesson_order": lesson.lesson_order, "is_required": lesson.is_required,
        "status": statuses.get(lesson.id, "available"),
        "exercises": [exercise_payload(db, user.id, e) for e in lesson.exercises],
        "prev_lesson_id": ordered[idx - 1].id if idx > 0 else None,
        "next_lesson_id": (
            ordered[idx + 1].id if idx + 1 < len(ordered) and statuses.get(ordered[idx + 1].id) != "locked" else None
        ),
        "can_complete": pt.lesson_requirements_met(db, user.id, lesson),
    }


@router.post("/{lesson_id}/complete")
def complete(lesson_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Completes the lesson only if every mandatory exercise has a passing submission (checked on the server)."""
    lesson = _accessible_lesson(db, user, lesson_id)
    if not pt.complete_lesson(db, user.id, lesson):
        raise HTTPException(status_code=409, detail="Pass all mandatory exercises in this lesson before completing it")
    db.commit()
    return {"status": "completed", "lesson_id": lesson.id}
