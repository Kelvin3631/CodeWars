from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import LoginIn, RegisterIn, TokenOut, UserOut
from app.services.authentication import create_access_token, hash_password, verify_password
from app.services.progress_tracking import log_activity
from app.utils.ratelimit import auth_limiter

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Verified against when the account does not exist, so login timing doesn't reveal valid usernames
_DUMMY_HASH = hash_password("dummy-password-1")


@router.post("/register", response_model=TokenOut, status_code=201, dependencies=[Depends(auth_limiter)])
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    exists = db.scalar(
        select(User).where(or_(func.lower(User.email) == email, func.lower(User.username) == data.username.lower()))
    )
    if exists:
        raise HTTPException(status_code=409, detail="An account with that username or email already exists")
    user = User(
        full_name=data.full_name.strip(), username=data.username, email=email,
        password_hash=hash_password(data.password), role="student",  # role is never client-controlled
    )
    db.add(user)
    db.flush()
    log_activity(db, user.id, "registered", "Joined Code Wars")
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_access_token(user.id, user.token_version), user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenOut, dependencies=[Depends(auth_limiter)])
def login(data: LoginIn, db: Session = Depends(get_db)):
    ident = data.identifier.strip().lower()
    user = db.scalar(select(User).where(or_(func.lower(User.email) == ident, func.lower(User.username) == ident)))
    ok = verify_password(data.password, user.password_hash if user else _DUMMY_HASH)
    if not user or not ok:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username/email or password")
    if user.account_status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is suspended")
    return TokenOut(access_token=create_access_token(user.id, user.token_version), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/logout-all", status_code=204)
def logout_all(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Invalidate every token issued so far for this account (session management)."""
    user.token_version += 1
    db.commit()
