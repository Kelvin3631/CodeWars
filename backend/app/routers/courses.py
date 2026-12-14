from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Course, ProgrammingLanguage, User
from app.services import progress_tracking as pt

router = APIRouter(prefix="/api/courses", tags=["courses"])


def course_payload(db: Session, user_id: int, course: Course, with_lessons: bool) -> dict:
    data = pt.compute_course_progress(db, user_id, course)
    locked = not pt.course_is_unlocked(db, user_id, course)
    out = {
        "id": course.id, "language_id": course.language_id, "title": course.title,
        "description": course.description, "level": course.level, "is_locked": locked,
        "progress_percentage": data["progress_percentage"],
        "completed_lessons": data["completed_lessons"], "total_lessons": data["total_lessons"],
        "lessons": [],
    }
    if with_lessons:
        statuses = pt.lesson_status_map(db, user_id, course)
        for l in pt.published_lessons(course):
            st = "locked" if locked else statuses[l.id]
            out["lessons"].append({
                "id": l.id, "title": l.title, "topic": l.topic, "lesson_order": l.lesson_order,
                "is_required": l.is_required, "status": st,
            })
    return out


@router.get("")
def list_courses(language_id: int | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = (
        select(Course).join(ProgrammingLanguage)
        .where(Course.is_published.is_(True), ProgrammingLanguage.is_active.is_(True))
        .order_by(Course.language_id, Course.level_order)
    )
    if language_id is not None:
        q = q.where(Course.language_id == language_id)
    return [course_payload(db, user.id, c, with_lessons=False) for c in db.scalars(q).all()]


@router.get("/{course_id}")
def get_course(course_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    course = db.get(Course, course_id)
    if not course or not course.is_published or not course.language.is_active:
        raise HTTPException(status_code=404, detail="Course not found")
    return course_payload(db, user.id, course, with_lessons=True)
