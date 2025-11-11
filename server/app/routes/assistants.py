"""Assistant CRUD endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db, Assistant
from app.models import AssistantCreate, AssistantUpdate, AssistantResponse
from typing import List
import uuid
import structlog

router = APIRouter()
logger = structlog.get_logger()


@router.post("/assistants", response_model=AssistantResponse, status_code=status.HTTP_201_CREATED, tags=["Assistants"])
async def create_assistant(assistant: AssistantCreate, db: Session = Depends(get_db)):
    """Create a new assistant."""
    assistant_id = str(uuid.uuid4())
    
    db_assistant = Assistant(
        id=assistant_id,
        name=assistant.name,
        system_prompt=assistant.system_prompt,
        provider=assistant.provider or "openai",
        temperature=assistant.temperature or 0.7,
        vector_db=assistant.vector_db or "chroma",
        ocr_on=assistant.ocr_on if assistant.ocr_on is not None else True
    )
    
    db.add(db_assistant)
    db.commit()
    db.refresh(db_assistant)
    
    logger.info("assistant_created", assistant_id=assistant_id, name=assistant.name)
    
    return AssistantResponse(
        id=db_assistant.id,
        name=db_assistant.name,
        system_prompt=db_assistant.system_prompt,
        provider=db_assistant.provider,
        temperature=db_assistant.temperature,
        vector_db=db_assistant.vector_db,
        ocr_on=db_assistant.ocr_on,
        created_at=db_assistant.created_at,
        updated_at=db_assistant.updated_at
    )


@router.get("/assistants/{assistant_id}", response_model=AssistantResponse, tags=["Assistants"])
async def get_assistant(assistant_id: str, db: Session = Depends(get_db)):
    """Get assistant by ID."""
    assistant = db.query(Assistant).filter(Assistant.id == assistant_id).first()
    if not assistant:
        raise HTTPException(status_code=404, detail="Assistant not found")
    
    return AssistantResponse(
        id=assistant.id,
        name=assistant.name,
        system_prompt=assistant.system_prompt,
        provider=assistant.provider,
        temperature=assistant.temperature,
        vector_db=assistant.vector_db,
        ocr_on=assistant.ocr_on,
        created_at=assistant.created_at,
        updated_at=assistant.updated_at
    )


@router.get("/assistants", response_model=List[AssistantResponse], tags=["Assistants"])
async def list_assistants(db: Session = Depends(get_db)):
    """List all assistants."""
    assistants = db.query(Assistant).all()
    return [
        AssistantResponse(
            id=a.id,
            name=a.name,
            system_prompt=a.system_prompt,
            provider=a.provider,
            temperature=a.temperature,
            vector_db=a.vector_db,
            ocr_on=a.ocr_on,
            created_at=a.created_at,
            updated_at=a.updated_at
        )
        for a in assistants
    ]


@router.patch("/assistants/{assistant_id}", response_model=AssistantResponse, tags=["Assistants"])
async def update_assistant(assistant_id: str, updates: AssistantUpdate, db: Session = Depends(get_db)):
    """Update assistant configuration."""
    assistant = db.query(Assistant).filter(Assistant.id == assistant_id).first()
    if not assistant:
        raise HTTPException(status_code=404, detail="Assistant not found")
    
    if updates.name is not None:
        assistant.name = updates.name
    if updates.system_prompt is not None:
        assistant.system_prompt = updates.system_prompt
    if updates.provider is not None:
        assistant.provider = updates.provider
    if updates.temperature is not None:
        assistant.temperature = updates.temperature
    if updates.vector_db is not None:
        assistant.vector_db = updates.vector_db
    if updates.ocr_on is not None:
        assistant.ocr_on = updates.ocr_on
    
    from datetime import datetime
    assistant.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(assistant)
    
    logger.info("assistant_updated", assistant_id=assistant_id)
    
    return AssistantResponse(
        id=assistant.id,
        name=assistant.name,
        system_prompt=assistant.system_prompt,
        provider=assistant.provider,
        temperature=assistant.temperature,
        vector_db=assistant.vector_db,
        ocr_on=assistant.ocr_on,
        created_at=assistant.created_at,
        updated_at=assistant.updated_at
    )


@router.delete("/assistants/{assistant_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Assistants"])
async def delete_assistant(assistant_id: str, db: Session = Depends(get_db)):
    """Delete assistant and its data."""
    assistant = db.query(Assistant).filter(Assistant.id == assistant_id).first()
    if not assistant:
        raise HTTPException(status_code=404, detail="Assistant not found")
    
    # Delete from vector store
    from app.vectorstore import get_vector_store
    try:
        store = get_vector_store(assistant.vector_db)
        store.delete_collection(f"assistant_{assistant_id}")
    except:
        pass
    
    # Delete from database
    db.delete(assistant)
    db.commit()
    
    logger.info("assistant_deleted", assistant_id=assistant_id)

