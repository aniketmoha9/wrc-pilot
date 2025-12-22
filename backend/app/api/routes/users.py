import uuid
from typing import Any, Dict, Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlmodel import Session

from app.utils.presto_helpers import row_to_user
from app.api.deps import (
    SessionDep,
    CurrentUser,
    get_current_active_superuser,
)
from app.core.security import verify_password, get_password_hash
from app.core.config import settings

from app import crud
from app.models import (
    User,             
    UserCreate,
    UserUpdate,
    UserUpdateMe,
    UserRegister,
    UserPublic,
    UsersPublic,
    UpdatePassword,
    Message,
)


router = APIRouter()


@router.get(
    "/",
    dependencies=[Depends(get_current_active_superuser)],
    response_model=UsersPublic,
)
def read_users(session: SessionDep, skip: int = 0, limit: int = 100) -> Any:
    """Retrieve users"""

    cnt_stmt = text("SELECT count(*) AS c FROM users")
    total = session.exec(cnt_stmt).scalar_one()

    start = skip + 1
    end = skip + limit

    stmt = text("""
        WITH ranked AS (
            SELECT
                id,
                email,
                is_active,
                is_superuser,
                full_name,
                row_number() OVER (ORDER BY email ASC, id) AS rn
            FROM users
        )
        SELECT id, email, is_active, is_superuser, full_name
        FROM ranked
        WHERE rn BETWEEN :start AND :end
    """).bindparams(start=start, end=end)

    rows = session.exec(stmt).mappings().all()
    data = [
        {
            "id": r["id"],
            "email": r["email"],
            "is_active": bool(r["is_active"]),
            "is_superuser": bool(r["is_superuser"]),
            "full_name": r.get("full_name"),
        }
        for r in rows
    ]
    return UsersPublic(data=data, count=int(total))


@router.post(
    "/", dependencies=[Depends(get_current_active_superuser)], response_model=UserPublic
)
def create_user(*, session: SessionDep, user_in: UserCreate) -> Any:
    """Create new user."""

    user = crud.get_user_by_email(session=session, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user = crud.create_user(session=session, user_create=user_in)
    # response_model=UserPublic will exclude hashed_password
    return user


@router.patch("/me", response_model=UserPublic, deprecated=True)
def update_user_me(
    *, session: SessionDep, user_in: UserUpdateMe, current_user: CurrentUser
) -> Any:
    """Update own user."""

    if user_in.email:
        existing_user = crud.get_user_by_email(session=session, email=user_in.email)
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )

    updates: Dict[str, Any] = {}
    params: Dict[str, Any] = {"id": str(current_user.id)}
    if user_in.email is not None:
        updates["email"] = str(user_in.email)
    if user_in.full_name is not None:
        updates["full_name"] = str(user_in.full_name)

    if updates:
        set_clauses = []
        for i, (col, val) in enumerate(updates.items(), start=1):
            p = f"p{i}"
            set_clauses.append(f"{col} = :{p}")
            params[p] = val

        upd = text(f"""
            UPDATE users
            SET {', '.join(set_clauses)}
            WHERE id = CAST(:id AS UUID)
        """).bindparams(**params)
        session.exec(upd)
        session.commit()

    sel = text("""
        SELECT id, email, hashed_password, is_active, is_superuser, full_name
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(current_user.id))
    row = session.exec(sel).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="User not found after update")
    user = row_to_user(row)
    return user  


@router.patch("/me/password", response_model=Message, deprecated=True)
def update_password_me(
    *, session: SessionDep, body: UpdatePassword, current_user: CurrentUser
) -> Any:
    """Update own password."""

    if not verify_password(body.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
    if body.current_password == body.new_password:
        raise HTTPException(
            status_code=400, detail="New password cannot be the same as the current one"
        )

    hashed_password = get_password_hash(body.new_password)
    upd = text("""
        UPDATE users
        SET hashed_password = :hp
        WHERE id = CAST(:id AS UUID)
    """).bindparams(hp=str(hashed_password), id=str(current_user.id))
    session.exec(upd)
    session.commit()
    return Message(message="Password updated successfully")


@router.get("/me", response_model=UserPublic)
def read_user_me(current_user: CurrentUser) -> Any:
    """
    Get current user.
    """
    return current_user


@router.post("/signup", response_model=UserPublic)
def register_user(session: SessionDep, user_in: UserRegister) -> Any:
    """Create new user without the need to be logged in."""

    if not settings.SIGNUP_ACCESS_PASSWORD.strip():
        raise HTTPException(status_code=400, detail="Signup is not allowed")
    if user_in.access_password != settings.SIGNUP_ACCESS_PASSWORD:
        raise HTTPException(status_code=403, detail="Invalid access password")

    user = crud.get_user_by_email(session=session, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system",
        )
    user_create = UserCreate.model_validate(user_in)
    user = crud.create_user(session=session, user_create=user_create)
    return user


@router.get("/{user_id}", response_model=UserPublic)
def read_user_by_id(user_id: uuid.UUID, session: SessionDep, current_user: CurrentUser) -> UserPublic:
    """Get a specific user by id"""

    params = {"id": str(user_id)}
    sql = text("""
        SELECT
            id,
            email,
            full_name,
            is_active,
            is_superuser
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(**params)

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    is_self = str(getattr(current_user, "id", "")) == str(row["id"])
    if not (is_self or getattr(current_user, "is_superuser", False)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough privileges"
        )

    return dict(row)  


@router.patch(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superuser)],
    response_model=UserPublic,
    deprecated=True,
)
def update_user(
    *,
    session: SessionDep,
    user_id: uuid.UUID,
    user_in: UserUpdate,
) -> Any:
    """Update a user (admin)."""

    sel = text("""
        SELECT id, email, hashed_password, is_active, is_superuser, full_name
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(user_id))
    row = session.exec(sel).mappings().first()
    if not row:
        raise HTTPException(
            status_code=404,
            detail="The user with this id does not exist in the system",
        )
    db_user = row_to_user(row)

    # email uniqueness check
    if user_in.email:
        existing_user = crud.get_user_by_email(session=session, email=user_in.email)
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )

    db_user = crud.update_user(session=session, db_user=db_user, user_in=user_in)
    return db_user


@router.delete("/me", response_model=Message)
def delete_user_me(session: SessionDep, current_user: CurrentUser) -> Message:
    """Delete own user."""
    if current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )

    del_stmt = text("""
        DELETE FROM users
        WHERE CAST(id AS VARCHAR) = :id
    """).bindparams(id=str(current_user.id))

    session.exec(del_stmt)
    session.commit()
    return Message(message="User deleted successfully")


@router.delete("/{user_id}", dependencies=[Depends(get_current_active_superuser)])
def delete_user(
    session: SessionDep, current_user: CurrentUser, user_id: uuid.UUID
) -> Message:
    """Delete a user (admin only)."""

    sel = text("""
        SELECT id, is_superuser
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(user_id))
    row = session.exec(sel).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")

    # Prevent superuser deleting self (matches original intent)
    if str(user_id) == str(current_user.id):
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )

    # Delete target user
    del_stmt = text("""
        DELETE FROM users
        WHERE CAST(id AS VARCHAR) = :id
    """).bindparams(id=str(user_id))

    session.exec(del_stmt)
    session.commit()
    return Message(message="User deleted successfully")