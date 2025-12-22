from collections.abc import Generator
from typing import Annotated
import uuid
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlmodel import Session
from sqlalchemy import text
from app.core import security
from app.core.config import settings
from app.core.db import engine
from app.models import TokenPayload
from app.models import User


reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/login/access-token"
)


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_current_user(session: SessionDep, token: TokenDep) -> User:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (InvalidTokenError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    if not token_data.sub:
        raise HTTPException( 
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid token subject"
        )
    
    stmt = text("""
        SELECT
            id,
            email,
            hashed_password,
            is_active,
            is_superuser,
            full_name
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(token_data.sub))

    row = session.exec(stmt).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")

    user_id = row["id"]
    if not isinstance(user_id, uuid.UUID):
        user_id = uuid.UUID(str(user_id))

    user = User(
        id=user_id,
        email=row["email"],
        hashed_password=row["hashed_password"],
        is_active=bool(row["is_active"]),
        is_superuser=bool(row["is_superuser"]),
        full_name=row.get("full_name"),
    )

    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_active_superuser(current_user: CurrentUser) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
    return current_user