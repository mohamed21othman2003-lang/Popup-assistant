"""Test document ingestion."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from io import BytesIO

client = TestClient(app)
API_KEY = "dev-local-key"


@pytest.fixture
def demo_assistant():
    """Create a demo assistant for testing."""
    response = client.post(
        "/assistants",
        headers={"x-api-key": API_KEY},
        json={
            "name": "Test Assistant",
            "provider": "openai",
            "ocr_on": True
        }
    )
    assert response.status_code == 201
    return response.json()


def test_ingest_text_file(demo_assistant):
    """Test ingesting a text file."""
    assistant_id = demo_assistant["id"]
    
    text_content = b"The Eiffel Tower is located in Paris, France. It was built in 1889 and is 330 meters tall."
    
    response = client.post(
        "/ingest",
        headers={"x-api-key": API_KEY},
        data={"assistant_id": assistant_id},
        files={"files": ("test.txt", text_content, "text/plain")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["stats"]["files_processed"] >= 1
    assert data["stats"]["chunks_created"] > 0


def test_ingest_direct_text(demo_assistant):
    """Test ingesting direct text."""
    assistant_id = demo_assistant["id"]
    
    response = client.post(
        "/ingest",
        headers={"x-api-key": API_KEY},
        data={
            "assistant_id": assistant_id,
            "text": "Python is a programming language created by Guido van Rossum in 1991."
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["stats"]["chunks_created"] > 0

