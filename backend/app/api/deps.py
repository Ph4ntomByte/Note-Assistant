import uuid
from typing import Optional

from fastapi import Depends, Cookie, Response, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.auth_service import decode_token, get_user_by_id
from app.services.note_service import NoteService
from app.services.notes_storage import NotesStorage
from app.services.guest_storage import GuestStorage
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not token:
        return None
    user_id = decode_token(token)
    if not user_id:
        return None
    return get_user_by_id(db, user_id)


def get_note_service(
    response: Response,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    guest_id: Optional[str] = Cookie(default=None)
) -> NoteService:
    if current_user:
        storage = NotesStorage(user_id=current_user.id, db=db)
        return NoteService(storage=storage)

    if not guest_id:
        guest_id = str(uuid.uuid4())
        response.set_cookie(
            key="guest_id",
            value=guest_id,
            httponly=True,
            samesite="lax",
            max_age=24 * 60 * 60
        )

    storage = GuestStorage(session_id=f"guest_{guest_id}")
    return NoteService(storage=storage)


def get_note_service_authenticated(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
) -> NoteService:
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    storage = NotesStorage(user_id=current_user.id, db=db)
    return NoteService(storage=storage)