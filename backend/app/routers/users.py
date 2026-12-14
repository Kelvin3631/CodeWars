from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Certificate, ProgrammingLanguage, User, UserActivity
from app.schemas import PasswordChangeIn, ProfileUpdateIn, TokenOut, UserOut
from app.services.authentication import create_access_token, hash_password, verify_password
from app.services.progress_tracking import log_activity
from app.utils.ratelimit import auth_limiter

router = APIRouter(prefix="/api/users", tags=["users"])


@router.patch("/me", response_model=UserOut)
def update_profile(data: ProfileUpdateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.email and data.email.lower() != user.email:
        taken = db.scalar(select(User).where(func.lower(User.email) == data.email.lower(), User.id != user.id))
        if taken:
            raise HTTPException(status_code=409, detail="That email is already in use")
        user.email = data.email.lower()
    if data.full_name:
        user.full_name = data.full_name.strip()
    log_activity(db, user.id, "profile_updated", "Updated profile")
    db.commit()
    db.refresh(user)
    return user


@router.post("/me/password", response_model=TokenOut, dependencies=[Depends(auth_limiter)])
def change_password(data: PasswordChangeIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.password_hash = hash_password(data.new_password)
    user.token_version += 1  # signs out every other session
    log_activity(db, user.id, "password_changed", "Changed password")
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_access_token(user.id, user.token_version), user=UserOut.model_validate(user))


@router.get("/me/history")
def learning_history(limit: int = 50, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    rows = db.scalars(
        select(UserActivity).where(UserActivity.user_id == user.id).order_by(UserActivity.created_at.desc(), UserActivity.id.desc()).limit(limit)
    ).all()
    return [{"id": r.id, "type": r.activity_type, "description": r.description, "created_at": r.created_at} for r in rows]
