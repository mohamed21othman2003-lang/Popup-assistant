"""Database models and session management."""
from sqlalchemy import Column, String, Float, Boolean, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()


class Assistant(Base):
    """Assistant configuration table."""
    __tablename__ = "assistants"
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    system_prompt = Column(Text, nullable=True)
    provider = Column(String, default="openai")
    temperature = Column(Float, default=0.7)
    vector_db = Column(String, default="chroma")
    ocr_on = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Database setup
def get_engine(db_path: str):
    """Create database engine."""
    if db_path != ":memory:":
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # SQLite threading configuration
    connect_args = {"check_same_thread": False} if "sqlite" in db_path or db_path == ":memory:" else {}
    
    engine = create_engine(
        f"sqlite:///{db_path}" if db_path != ":memory:" else "sqlite:///:memory:",
        echo=False,
        connect_args=connect_args
    )
    Base.metadata.create_all(engine)
    return engine


def get_session_maker(engine):
    """Create session maker."""
    return sessionmaker(bind=engine, autocommit=False, autoflush=False)


# Global session (will be initialized in main.py)
SessionLocal = None


def init_db(db_path: str):
    """Initialize database."""
    global SessionLocal
    engine = get_engine(db_path)
    SessionLocal = get_session_maker(engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

