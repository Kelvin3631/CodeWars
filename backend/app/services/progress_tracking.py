"""Progression rules, computed from persisted data (never from page views).

Rules
- A language has up to three level-courses (beginner -> intermediate -> advanced).
  A course is unlocked only when the previous published course of that language is completed.
- Inside a course, a lesson is unlocked when every earlier *required* lesson is completed.
- A lesson is completed only when all of its mandatory exercises have a passing submission.
  A lesson with no exercises can be completed explicitly through the API.
- Course progress counts required activities: each required lesson, plus each mandatory exercise
  inside it. Opening a page contributes nothing.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Certificate, Course, CourseProgress, Exercise, Lesson, LessonProgress, ProgrammingLanguage, Submission,
    UserActivity, utcnow,
)

LEVEL_ORDER = {"beginner": 1, "intermediate": 2, "advanced": 3}


def log_activity(db: Session, user_id: int, activity_type: str, description: str) -> None:
    db.add(UserActivity(user_id=user_id, activity_type=activity_type, description=description[:300]))


def published_lessons(course: Course) -> list[Lesson]:
    return [l for l in course.lessons if l.is_published]


def passed_exercise_ids(db: Session, user_id: int, exercise_ids: list[int]) -> set[int]:
    if not exercise_ids:
        return set()
    rows = db.execute(
        select(Submission.exercise_id).where(
            Submission.user_id == user_id,
            Submission.exercise_id.in_(exercise_ids),
            Submission.status == "passed",
        ).distinct()
    ).all()
    return {r[0] for r in rows}


def completed_lesson_ids(db: Session, user_id: int, lesson_ids: list[int]) -> set[int]:
    if not lesson_ids:
        return set()
    rows = db.execute(
        select(LessonProgress.lesson_id).where(
            LessonProgress.user_id == user_id,
            LessonProgress.lesson_id.in_(lesson_ids),
            LessonProgress.status == "completed",
        )
    ).all()
    return {r[0] for r in rows}


def lesson_requirements_met(db: Session, user_id: int, lesson: Lesson) -> bool:
    mandatory = [e.id for e in lesson.exercises if e.is_mandatory]
    if not mandatory:
        return True
    return set(mandatory) <= passed_exercise_ids(db, user_id, mandatory)


def lesson_status_map(db: Session, user_id: int, course: Course) -> dict[int, str]:
    """lesson_id -> locked | available | in_progress | completed (sequential unlocking)."""
    lessons = published_lessons(course)
    done = completed_lesson_ids(db, user_id, [l.id for l in lessons])
    started = {
        r[0]
        for r in db.execute(
            select(LessonProgress.lesson_id).where(
                LessonProgress.user_id == user_id, LessonProgress.lesson_id.in_([l.id for l in lessons] or [0])
            )
        ).all()
    }
    result: dict[int, str] = {}
    blocked = False
    for lesson in lessons:
        if lesson.id in done:
            result[lesson.id] = "completed"
        elif blocked:
            result[lesson.id] = "locked"
        else:
            result[lesson.id] = "in_progress" if lesson.id in started else "available"
        if lesson.is_required and lesson.id not in done:
            blocked = True
    return result


def language_courses(db: Session, language_id: int, published_only: bool = True) -> list[Course]:
    q = select(Course).where(Course.language_id == language_id).order_by(Course.level_order)
    if published_only:
        q = q.where(Course.is_published.is_(True))
    return list(db.scalars(q).all())


def course_is_completed(db: Session, user_id: int, course: Course) -> bool:
    req = [l for l in published_lessons(course) if l.is_required]
    if not req:
        return False
    return {l.id for l in req} <= completed_lesson_ids(db, user_id, [l.id for l in req])


def course_is_unlocked(db: Session, user_id: int, course: Course) -> bool:
    courses = language_courses(db, course.language_id)
    for prev in courses:
        if prev.id == course.id:
            return True
        if not course_is_completed(db, user_id, prev):
            return False
    return False


def compute_course_progress(db: Session, user_id: int, course: Course) -> dict:
    req_lessons = [l for l in published_lessons(course) if l.is_required]
    total_lessons = len(req_lessons)
    done = completed_lesson_ids(db, user_id, [l.id for l in req_lessons])
    mandatory_ex = [e.id for l in req_lessons for e in l.exercises if e.is_mandatory]
    passed = passed_exercise_ids(db, user_id, mandatory_ex)
    total_activities = total_lessons + len(mandatory_ex)
    done_activities = len(done) + len(passed)
    pct = round(100 * done_activities / total_activities, 2) if total_activities else 0.0
    return {
        "completed_lessons": len(done),
        "total_lessons": total_lessons,
        "exercises_passed": len(passed),
        "exercises_total": len(mandatory_ex),
        "progress_percentage": pct,
        "completed": total_lessons > 0 and len(done) == total_lessons,
    }


def refresh_course_progress(db: Session, user_id: int, course: Course) -> CourseProgress:
    data = compute_course_progress(db, user_id, course)
    row = db.scalar(select(CourseProgress).where(CourseProgress.user_id == user_id, CourseProgress.course_id == course.id))
    if row is None:
        row = CourseProgress(user_id=user_id, course_id=course.id)
        db.add(row)
    row.progress_percentage = data["progress_percentage"]
    was_completed = row.status == "completed"
    row.status = "completed" if data["completed"] else "in_progress"
    if data["completed"] and not was_completed:
        row.completed_at = utcnow()
        log_activity(db, user_id, "course_completed", f"Completed course: {course.title}")
    elif not data["completed"]:
        row.completed_at = None
    db.flush()  # the session has autoflush off; make this row visible to the next lookup
    return row


def complete_lesson(db: Session, user_id: int, lesson: Lesson) -> bool:
    """Mark a lesson completed if (and only if) its requirements are satisfied. Returns True if now completed."""
    if not lesson_requirements_met(db, user_id, lesson):
        return False
    row = db.scalar(select(LessonProgress).where(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson.id))
    if row is None:
        row = LessonProgress(user_id=user_id, lesson_id=lesson.id)
        db.add(row)
    newly = row.status != "completed"
    row.status = "completed"
    if newly:
        row.completed_at = utcnow()
        log_activity(db, user_id, "lesson_completed", f"Completed lesson: {lesson.title}")
    db.flush()  # so the course percentage counts this lesson
    refresh_course_progress(db, user_id, lesson.course)
    return True


def ensure_lesson_started(db: Session, user_id: int, lesson: Lesson) -> None:
    row = db.scalar(select(LessonProgress).where(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson.id))
    if row is None:
        db.add(LessonProgress(user_id=user_id, lesson_id=lesson.id, status="in_progress"))
        db.flush()  # so complete_lesson finds this row instead of adding another


def lesson_is_accessible(db: Session, user_id: int, lesson: Lesson) -> bool:
    course = lesson.course
    if not course.is_published or not lesson.is_published or not course.language.is_active:
        return False
    if not course_is_unlocked(db, user_id, course):
        return False
    return lesson_status_map(db, user_id, course).get(lesson.id) != "locked"


def language_certificate_eligibility(db: Session, user_id: int, language: ProgrammingLanguage) -> dict:
    """Backend-side check used before issuing a certificate: every published level course completed,
    every required lesson done, every mandatory exercise passed."""
    courses = language_courses(db, language.id)
    missing: list[str] = []
    if not courses:
        missing.append("This language has no published courses")
    for c in courses:
        data = compute_course_progress(db, user_id, c)
        if not data["completed"]:
            missing.append(f"{c.level.title()} level is not complete")
        elif data["exercises_passed"] < data["exercises_total"]:
            missing.append(f"{c.level.title()} level has unpassed mandatory exercises")
    return {"eligible": not missing, "missing": missing}


def overall_stats(db: Session, user_id: int) -> dict:
    challenges = db.scalar(
        select(func.count(func.distinct(Submission.exercise_id))).where(
            Submission.user_id == user_id, Submission.status == "passed"
        )
    ) or 0
    certs = db.scalar(select(func.count(Certificate.id)).where(Certificate.user_id == user_id, Certificate.status == "valid")) or 0
    return {"challenges_completed": challenges, "certificates": certs}