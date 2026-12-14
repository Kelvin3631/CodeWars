from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Certificate, Course, ProgrammingLanguage, Submission, User, UserActivity
from app.routers.languages import language_summary
from app.services import progress_tracking as pt

router = APIRouter(prefix="/api/progress", tags=["progress"])


def _next_lessons(db: Session, user_id: int, langs: list[ProgrammingLanguage], limit: int = 4) -> list[dict]:
    out = []
    for lang in langs:
        for c in pt.language_courses(db, lang.id):
            if not pt.course_is_unlocked(db, user_id, c):
                break
            st = pt.lesson_status_map(db, user_id, c)
            nxt = next((l for l in pt.published_lessons(c) if st[l.id] in ("available", "in_progress")), None)
            if nxt:
                out.append({"lesson_id": nxt.id, "title": nxt.title, "language": lang.name, "level": c.level})
                break
    return out[:limit]


@router.get("")
def overview(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    langs = list(db.scalars(select(ProgrammingLanguage).where(ProgrammingLanguage.is_active.is_(True)).order_by(ProgrammingLanguage.id)).all())
    summaries = [language_summary(db, user.id, l) for l in langs]
    enrolled = [s for s in summaries if s["enrolled"]]
    completed = [s for s in summaries if s["completed"]]
    in_progress = [s for s in enrolled if not s["completed"]]
    total_lessons = sum(s["total_lessons"] for s in summaries)
    done_lessons = sum(s["completed_lessons"] for s in summaries)
    stats = pt.overall_stats(db, user.id)
    recent = db.scalars(
        select(UserActivity).where(UserActivity.user_id == user.id)
        .order_by(UserActivity.created_at.desc(), UserActivity.id.desc()).limit(8)
    ).all()
    certs = db.execute(
        select(Certificate, ProgrammingLanguage.name).join(ProgrammingLanguage, ProgrammingLanguage.id == Certificate.language_id)
        .where(Certificate.user_id == user.id, Certificate.status == "valid").order_by(Certificate.issued_at.desc())
    ).all()
    attempts = len(db.scalars(select(Submission.id).where(Submission.user_id == user.id)).all())
    return {
        "enrolled_languages": len(enrolled),
        "completed_courses": len(completed),
        "courses_in_progress": len(in_progress),
        "challenges_completed": stats["challenges_completed"],
        "assessment_attempts": attempts,
        "overall_progress": round(100 * done_lessons / total_lessons, 1) if total_lessons else 0.0,
        "languages": summaries,
        "recent_activity": [{"type": r.activity_type, "description": r.description, "created_at": r.created_at} for r in recent],
        "certificates": [
            {"id": c.id, "language": name, "certificate_number": c.certificate_number,
             "verification_code": c.verification_code, "issued_at": c.issued_at}
            for c, name in certs
        ],
        "recommended": _next_lessons(db, user.id, [l for l in langs if any(s["id"] == l.id and not s["completed"] for s in summaries)]),
    }


@router.get("/{course_id}")
def course_progress(course_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    course = db.get(Course, course_id)
    if not course or not course.is_published:
        raise HTTPException(status_code=404, detail="Course not found")
    data = pt.compute_course_progress(db, user.id, course)
    row = pt.refresh_course_progress(db, user.id, course)
    db.commit()
    return {
        "course_id": course.id, "level": course.level, **data,
        "status": row.status, "completed_at": row.completed_at,
        "is_locked": not pt.course_is_unlocked(db, user.id, course),
    }
