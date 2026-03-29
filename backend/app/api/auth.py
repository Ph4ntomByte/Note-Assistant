from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.services.auth_service import (
    register_user, authenticate_user, create_access_token,
    get_user_by_username, get_user_by_email
)

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: str
    username: str


@router.post("/register", response_model=AuthResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if len(body.username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters")
    if len(body.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    if get_user_by_username(db, body.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    if get_user_by_email(db, body.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    user = register_user(db, body.username, body.email, body.password)
    token = create_access_token(user.id)
    return AuthResponse(access_token=token, token_type="bearer", user_id=user.id, username=user.username)


@router.post("/login", response_model=AuthResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, body.username, body.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token(user.id)
    return AuthResponse(access_token=token, token_type="bearer", user_id=user.id, username=user.username)


@router.get("/me")
def me(db: Session = Depends(get_db), user_id: str = Depends(lambda: None)):
    return {"message": "use get_current_user dependency"}