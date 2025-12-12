from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from . import models, schemas, auth
from .logging_config import logger

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(login=user.login, password_hash=hashed_password)
    db.add(db_user)
    try:
        db.commit()
        db.refresh(db_user)
        logger.info(f"User created successfully: {user.login}")
        return db_user
    except IntegrityError:
        db.rollback()
        logger.error(f"User already exists: {user.login}")
        raise ValueError("Пользователь с таким логином уже существует")
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating user {user.login}: {str(e)}")
        raise

def get_user_by_login(db: Session, login: str):
    return db.query(models.User).filter(models.User.login == login).first()