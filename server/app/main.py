"""FastAPI application."""
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog
import time
from app.config import settings
from app.db import init_db
from app.routes import health, assistants, ingest, chat

# Configure structlog
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title="Assistant Popup API",
    description="Embeddable RAG chatbot with multi-provider LLM support",
    version="2.0.0"
)

# CORS
origins = settings.cors_origins.split(",") if settings.cors_origins != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Auth dependency
async def verify_api_key(x_api_key: str = Header(...)):
    """Verify API key."""
    if x_api_key != settings.assistant_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests."""
    start_time = time.time()
    response = await call_next(request)
    duration = (time.time() - start_time) * 1000
    
    logger.info(
        "request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round(duration, 2)
    )
    
    return response


# Startup/shutdown
@app.on_event("startup")
async def startup():
    """Initialize database and services."""
    init_db(settings.db_path)
    logger.info("app_started", provider=settings.llm_provider, vector_db=settings.vector_db)


@app.on_event("shutdown")
async def shutdown():
    """Cleanup."""
    logger.info("app_shutdown")


# Include routers (no auth on health and chat for public widget access)
app.include_router(health.router)
app.include_router(chat.router)  # Public for widget

# Protected routes
from fastapi import Depends as D
app.include_router(assistants.router, dependencies=[D(verify_api_key)])
app.include_router(ingest.router, dependencies=[D(verify_api_key)])


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions."""
    logger.error("unhandled_exception", path=request.url.path, error=str(exc), exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
