from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import ProgrammingLanguage, User
from app.schemas import LanguageOut
from app.services import progress_tracking as pt

router = APIRouter(prefix="/api/languages", tags=["languages"])


def language_summary(db: Session, user_id: int, lang: ProgrammingLanguage) -> dict:
    courses = pt.language_courses(db, lang.id)
    completed = total = 0
    activities_done = activities_total = 0
    current_level = None
    for c in courses:
        d = pt.compute_course_progress(db, user_id, c)
        completed += d["completed_lessons"]
        total += d["total_lessons"]
        activities_done += d["completed_lessons"] + d["exercises_passed"]
        activities_total += d["total_lessons"] + d["exercises_total"]
        if current_level is None and not d["completed"]:
            current_level = c.level
    pct = round(100 * activities_done / activities_total, 2) if activities_total else 0.0
    return {
        **LanguageOut.model_validate(lang).model_dump(),
        "progress_percentage": pct,
        "completed_lessons": completed,
        "total_lessons": total,
        "current_level": current_level or ("advanced" if courses else None),
        "enrolled": activities_done > 0,
        "completed": bool(courses) and current_level is None,
    }


@router.get("")
def list_languages(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    langs = db.scalars(select(ProgrammingLanguage).where(ProgrammingLanguage.is_active.is_(True)).order_by(ProgrammingLanguage.id)).all()
    return [language_summary(db, user.id, l) for l in langs]


@router.get("/{language_id}")
def get_language(language_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lang = db.get(ProgrammingLanguage, language_id)
    if not lang or not lang.is_active:
        raise HTTPException(status_code=404, detail="Language not found")
    return language_summary(db, user.id, lang)
