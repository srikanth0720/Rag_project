import re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import User
from security import create_token, get_current_user, hash_password, verify_password

router = APIRouter()
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def check_email(cls, value):
        value = value.strip().lower()
        if not EMAIL_PATTERN.match(value):
            raise ValueError("Enter a valid email address.")
        return value


class LoginRequest(BaseModel):
    email: str
    password: str


def user_info(user):
    return {"id": user.id, "name": user.name, "email": user.email}


@router.post("/auth/register", status_code=201)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    name = request.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Please enter your name.")

    exists = db.scalar(select(User).where(User.email == request.email))
    if exists:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(name=name, email=request.email, password_hash=hash_password(request.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two people registered the same email at the same moment
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    return {"token": create_token(user.id), "user": user_info(user)}


@router.post("/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    email = request.email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))

    # Same message for "no such user" and "wrong password" so emails can't be guessed.
    if user is None or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")

    return {"token": create_token(user.id), "user": user_info(user)}


@router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {"user": user_info(user)}
