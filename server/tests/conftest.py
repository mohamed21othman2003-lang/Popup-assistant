"""Pytest configuration."""
import pytest
import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db import Base, init_db


@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    """Set up test environment."""
    # Use in-memory database for tests
    test_db = ":memory:"
    chroma_dir = tempfile.mkdtemp()
    
    os.environ["DB_PATH"] = test_db
    os.environ["ASSISTANT_API_KEY"] = "dev-local-key"
    os.environ["OPENAI_API_KEY"] = "sk-test-key"
    os.environ["GOOGLE_API_KEY"] = "test-key"
    os.environ["VECTOR_DB"] = "chroma"
    os.environ["CHROMA_DIR"] = chroma_dir
    
    # Initialize database for tests
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.db import Base, SessionLocal as SL
    import app.db as db_module
    
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    db_module.SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    
    yield
    
    # Cleanup
    import shutil
    if os.path.exists(chroma_dir):
        shutil.rmtree(chroma_dir, ignore_errors=True)
