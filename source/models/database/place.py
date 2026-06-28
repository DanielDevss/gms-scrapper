from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from source.config.database import Base

class Place(Base):
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ref = Column(String(64), nullable=False, index=True)
    title = Column(String(125), nullable=False)
    map_url = Column(Text, nullable=False)
    stars = Column(Float, nullable=False)
    reviews = Column(Integer, nullable=False)
    phone = Column(String(15), nullable=True)
    image_url = Column(String(250), nullable=True)
    website = Column(String(250), nullable=True)
    address = Column(String(100), nullable=True)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.now())
    updated_at = Column(DateTime, default=datetime.now(), onupdate=datetime.now())

    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="places")

    def __repr__(self):
        return f"<Place title={self.title} ref={self.ref}>"