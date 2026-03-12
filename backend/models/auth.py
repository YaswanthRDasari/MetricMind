"""SQLAlchemy ORM models for users / auth."""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(128), nullable=False, unique=True, index=True)
    email = Column(String(256), nullable=True, unique=True)
    hashed_password = Column(String(256), nullable=False)
    role = Column(String(32), default="user")   # "admin" | "user"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
