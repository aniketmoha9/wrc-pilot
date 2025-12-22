import uuid
from typing import Any, Optional
from sqlalchemy import text
from sqlmodel import Session, select
from app.core.security import get_password_hash, verify_password
from app.models import User, UserCreate, UserUpdate 
from app.utils.presto_helpers import row_to_user


def create_user(*, session: Session, user_create: UserCreate) -> User:
    new_id = uuid.uuid4()
    hashed = get_password_hash(user_create.password)

    insert_stmt = text("""
        INSERT INTO users (
            id, email, hashed_password, is_active, is_superuser, full_name
        )
        VALUES (
            CAST(:id AS UUID), :email, :hashed_password, :is_active, :is_superuser, :full_name
        )
    """).bindparams(
        id=str(new_id),
        email=str(user_create.email),
        hashed_password=str(hashed),
        is_active=bool(user_create.is_active),
        is_superuser=bool(user_create.is_superuser),
        full_name=str(user_create.full_name) if user_create.full_name is not None else None,
    )
    session.exec(insert_stmt)
    session.commit()
    select_stmt = text("""
        SELECT id, email, hashed_password, is_active, is_superuser, full_name
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(new_id))
    row = session.exec(select_stmt).mappings().first()
    user = row_to_user(row)
    assert user is not None, "Insert succeeded but could not re-read user"
    return user


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    updates = {}
    params = {"id": str(db_user.id)}
    # Take only fields explicitly provided
    user_data = user_in.model_dump(exclude_unset=True)

    if "email" in user_data and user_data["email"] is not None:
        updates["email"] = str(user_data["email"])
    if "full_name" in user_data and user_data["full_name"] is not None:
        updates["full_name"] = str(user_data["full_name"])
    if "is_active" in user_data and user_data["is_active"] is not None:
        updates["is_active"] = bool(user_data["is_active"])
    if "is_superuser" in user_data and user_data["is_superuser"] is not None:
        updates["is_superuser"] = bool(user_data["is_superuser"])
    if "password" in user_data and user_data["password"]:
        updates["hashed_password"] = get_password_hash(user_data["password"])
    if not updates:
        return db_user
    set_clauses = []
    for i, (col, val) in enumerate(updates.items(), start=1):
        param_name = f"p{i}"
        set_clauses.append(f"{col} = :{param_name}")
        params[param_name] = val
    update_sql = f"""
        UPDATE users
        SET {', '.join(set_clauses)}
        WHERE CAST(id AS VARCHAR) = :id
    """
    update_stmt = text(update_sql).bindparams(**params)
    session.exec(update_stmt)
    session.commit()
    select_stmt = text("""
        SELECT id, email, hashed_password, is_active, is_superuser, full_name
        FROM users
        WHERE CAST(id AS VARCHAR) = :id
        LIMIT 1
    """).bindparams(id=str(db_user.id))

    row = session.exec(select_stmt).mappings().first()
    user = row_to_user(row)
    return user


def get_user_by_email(*, session: Session, email: str) -> Optional[User]:
    select_stmt = text("""
        SELECT id, email, hashed_password, is_active, is_superuser, full_name
        FROM users
        WHERE lower(email) = lower(:email)
        LIMIT 1
    """).bindparams(email=str(email))
    row = session.exec(select_stmt).mappings().first()
    return row_to_user(row)


def authenticate(*, session: Session, email: str, password: str) -> Optional[User]:
    db_user = get_user_by_email(session=session, email=email)
    if not db_user:
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user