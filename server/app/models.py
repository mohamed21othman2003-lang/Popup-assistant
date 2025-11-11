"""Pydantic models for API requests/responses."""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime


class ProviderConfig(BaseModel):
    """LLM provider configuration."""
    provider: Literal["openai", "google", "groq"] = "openai"
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(1000, gt=0, le=4000)


class RAGConfig(BaseModel):
    """RAG configuration."""
    top_k: int = Field(5, gt=0, le=20)
    chunk_size: int = Field(600, gt=0, le=2000)
    chunk_overlap: int = Field(100, gt=0, le=500)


class AssistantCreate(BaseModel):
    """Create assistant request."""
    name: str = Field(..., min_length=1, max_length=100)
    system_prompt: Optional[str] = Field(None, max_length=2000)
    provider: Optional[str] = Field("openai", pattern="^(openai|google|groq)$")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0)
    vector_db: Optional[str] = Field("chroma", pattern="^(chroma|faiss)$")
    ocr_on: Optional[bool] = True


class AssistantUpdate(BaseModel):
    """Update assistant request."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    system_prompt: Optional[str] = Field(None, max_length=2000)
    provider: Optional[str] = Field(None, pattern="^(openai|google|groq)$")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    vector_db: Optional[str] = Field(None, pattern="^(chroma|faiss)$")
    ocr_on: Optional[bool] = None


class AssistantResponse(BaseModel):
    """Assistant response."""
    id: str
    name: str
    system_prompt: Optional[str]
    provider: str
    temperature: float
    vector_db: str
    ocr_on: bool
    created_at: datetime
    updated_at: datetime


class ChatMessage(BaseModel):
    """Chat message."""
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    """Chat request."""
    assistant_id: str
    messages: List[ChatMessage]
    stream: bool = False


class Source(BaseModel):
    """Retrieved source."""
    doc_id: str
    chunk_preview: str
    score: float


class ChatResponse(BaseModel):
    """Chat response."""
    answer: str
    sources: Optional[List[Source]] = []


class IngestRequest(BaseModel):
    """Ingest request (from form or JSON)."""
    assistant_id: str
    text: Optional[str] = None
    url: Optional[str] = None


class IngestResponse(BaseModel):
    """Ingest response."""
    ok: bool
    stats: dict


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"

