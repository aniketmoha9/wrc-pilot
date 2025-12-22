import uuid
from datetime import datetime
from sqlalchemy import text
from sqlmodel import Session, create_engine
from app.core.config import settings
from app.core.security import get_password_hash
from app.tables import PrestoIcebergTableCreator



connect_args={
    'protocol': 'https',
}
engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI), connect_args=connect_args)



def init_db(session: Session, drop_and_create=True) -> None:
    """Initialize the database and create a default superuser if not exists""" 

    table_creator = PrestoIcebergTableCreator(engine)
    if drop_and_create:
        res = table_creator.drop_all_tables()
        results = table_creator.create_all_tables() 
    
    try:
        with session.connection() as connection:
            result = connection.execute(text(
                "SELECT id, email FROM users WHERE email = :email LIMIT 1"
            ), {"email": settings.FIRST_SUPERUSER})
            
            user_row = result.fetchone()
            
            if not user_row:
                connection.execute(text("""
                    INSERT INTO users (
                        id, email, hashed_password, is_active, is_superuser
                    ) VALUES (
                        CAST(:id AS UUID), :email, :hashed_password, :is_active, :is_superuser
                    )
                """), {
                    "id": str(uuid.uuid4()),
                    "email": settings.FIRST_SUPERUSER,
                    "hashed_password": get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
                    "is_active": True,
                    "is_superuser": True
                })
                connection.commit()
                print(f"Created superuser: {settings.FIRST_SUPERUSER}")
            else:
                print(f"Superuser already exists: {user_row[1]}")
                
    except Exception as e:
        print(f"Error checking/creating superuser: {str(e)}")



def get_db():
    """Yield a database session"""
    with Session(engine) as session:
        yield session