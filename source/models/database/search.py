from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from source.config.database import Base

class Search(Base):
    __tablename__ = "searches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ref = Column(String(64), index=True, nullable=False, unique=True)
    query = Column(String(100), nullable=False)
    location = Column(String(100), nullable=False)
    running = Column(Boolean, default=True, index=True)
    error = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=datetime.now())
    updated_at = Column(DateTime, default=datetime.now(), onupdate=datetime.now())

    places = relationship("Place", back_populates="search", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Search ref={self.ref}>"