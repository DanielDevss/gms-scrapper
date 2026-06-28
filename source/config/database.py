from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///app.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=False
)

SessionLocal = sessionmaker(autoflush=False, bind=engine)

Base = declarative_base()

def init_db ():
    """Crea las tablas si no existen. Llamar una vez al iniciar el app."""
    Base.metadata.create_all(bind=engine)

def get_session ():
    """Devuelve una sola sesión nueva. Usar con context manager o cerrar manualmente"""
    return SessionLocal()