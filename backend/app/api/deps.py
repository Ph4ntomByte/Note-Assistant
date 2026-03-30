from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.auth_service import decode_token, get_user_by_id
from app.services.session_manager import SessionManager
from app.services.note_service import NoteService
from app.services.notes_storage import NotesStorage
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def get_note_service(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> NoteService:
    session = SessionManager().get_or_create(current_user.id)
    storage = NotesStorage(user_id=current_user.id, db=db)
    return NoteService(storage=storage, vector_store=session.vector_store)