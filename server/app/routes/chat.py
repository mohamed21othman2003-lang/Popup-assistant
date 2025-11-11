"""Chat endpoint with RAG."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db, Assistant
from app.models import ChatRequest, ChatResponse, Source
from app.retriever import retrieve_context
from app.llm import get_provider
import structlog

router = APIRouter()
logger = structlog.get_logger()


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Chat with RAG.
    
    - Retrieves relevant context from vector store
    - Builds messages with system prompt + context
    - Calls LLM provider
    - Returns answer with sources
    """
    # Get assistant config
    assistant = db.query(Assistant).filter(Assistant.id == request.assistant_id).first()
    if not assistant:
        raise HTTPException(status_code=404, detail="Assistant not found")
    
    # Get last user message
    user_message = None
    for msg in reversed(request.messages):
        if msg.role == "user":
            user_message = msg.content
            break
    
    if not user_message:
        raise HTTPException(status_code=400, detail="No user message found")
    
    # Retrieve context
    context_results = await retrieve_context(
        assistant_id=request.assistant_id,
        query=user_message,
        top_k=5,
        vector_db=assistant.vector_db
    )
    
    # Build messages for LLM
    llm_messages = []
    
    # System prompt
    system_content = assistant.system_prompt or "You are a helpful assistant."
    
    # Add context if available
    if context_results:
        context_texts = []
        for i, result in enumerate(context_results, 1):
            context_texts.append(f"[{i}] {result['text']}")
        
        context_block = "\n\n".join(context_texts)
        system_content += f"\n\nRelevant context:\n{context_block}"
    
    llm_messages.append({"role": "system", "content": system_content})
    
    # Add conversation history
    for msg in request.messages:
        llm_messages.append({"role": msg.role, "content": msg.content})
    
    # Call LLM
    try:
        llm = get_provider(assistant.provider)
        answer = await llm.generate(
            messages=llm_messages,
            temperature=assistant.temperature,
            max_tokens=1000
        )
    except Exception as e:
        logger.error("llm_failed", error=str(e), assistant_id=request.assistant_id)
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")
    
    # Format sources
    sources = []
    for result in context_results[:3]:
        meta = result.get("metadata", {})
        sources.append(Source(
            doc_id=meta.get("source", "unknown"),
            chunk_preview=result["text"][:150],
            score=result.get("score", 0.0)
        ))
    
    logger.info("chat_complete", assistant_id=request.assistant_id, num_sources=len(sources))
    
    return ChatResponse(answer=answer, sources=sources)

