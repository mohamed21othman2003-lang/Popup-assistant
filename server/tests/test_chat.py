"""Test chat endpoint with RAG."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import AsyncMock, patch

client = TestClient(app)
API_KEY = "dev-local-key"


@pytest.fixture
def demo_assistant_with_data():
    """Create assistant and ingest test data."""
    # Create assistant
    response = client.post(
        "/assistants",
        headers={"x-api-key": API_KEY},
        json={"name": "Test Bot", "provider": "openai"}
    )
    assistant_id = response.json()["id"]
    
    # Ingest test data
    client.post(
        "/ingest",
        headers={"x-api-key": API_KEY},
        data={
            "assistant_id": assistant_id,
            "text": "The capital of France is Paris. Paris is known for the Eiffel Tower."
        }
    )
    
    return assistant_id


@pytest.fixture
def mock_llm():
    """Mock LLM provider."""
    with patch('app.llm.get_provider') as mock:
        provider = AsyncMock()
        provider.generate = AsyncMock(return_value="Paris is the capital of France, as mentioned in the context.")
        mock.return_value = provider
        yield provider


def test_chat_with_context(demo_assistant_with_data, mock_llm):
    """Test chat with RAG context."""
    assistant_id = demo_assistant_with_data
    
    response = client.post(
        "/chat",
        json={
            "assistant_id": assistant_id,
            "messages": [{"role": "user", "content": "What is the capital of France?"}],
            "stream": False
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert len(data["answer"]) > 0
    assert "sources" in data
    
    # Verify LLM was called
    assert mock_llm.generate.called


def test_chat_without_context(mock_llm):
    """Test chat without ingested data."""
    # Create assistant without data
    response = client.post(
        "/assistants",
        headers={"x-api-key": API_KEY},
        json={"name": "Empty Bot"}
    )
    assistant_id = response.json()["id"]
    
    response = client.post(
        "/chat",
        json={
            "assistant_id": assistant_id,
            "messages": [{"role": "user", "content": "Hello"}]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data


def test_chat_nonexistent_assistant():
    """Test chat with non-existent assistant."""
    response = client.post(
        "/chat",
        json={
            "assistant_id": "nonexistent-id",
            "messages": [{"role": "user", "content": "Hello"}]
        }
    )
    
    assert response.status_code == 404

