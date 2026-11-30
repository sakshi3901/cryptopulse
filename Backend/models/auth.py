from databases.connection import Base
from sqlalchemy.sql import func
from sqlalchemy import Column, Integer, String, DateTime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )
    password = Column(String(100), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )