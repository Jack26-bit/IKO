from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from typing import Optional

from database.database import get_db
from models.user import User

# Use pbkdf2_sha256 which works reliably on Python 3.13
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_current_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).first()
    if not user:
        # Use a pre-computed pbkdf2_sha256 hash for "local" to avoid hashing issues in tests
        default_hash = "$pbkdf2-sha256$29000$GJhR7nqMsHGv$5nOipSw0cGJHFgTDVPqvPTt4Db9pzUgx3fGY5Sb7EYE"
        user = User(
            email="you@iko.local",
            username="Wanderer",
            hashed_password=default_hash,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def get_optional_current_user(db: Session = Depends(get_db)) -> Optional[User]:
    return db.query(User).first()