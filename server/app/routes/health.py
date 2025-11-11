"""Health check endpoint."""
from fastapi import APIRouter
from app.models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health():
    """Health check."""
    return HealthResponse(status="ok")

