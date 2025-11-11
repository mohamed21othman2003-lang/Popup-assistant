"""Document ingestion endpoint."""
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db, Assistant
from app.models import IngestResponse
from app import ocr, embeddings
from app.vectorstore import get_vector_store
import structlog
import uuid

router = APIRouter()
logger = structlog.get_logger()

ALLOWED_TYPES = {".pdf", ".png", ".jpg", ".jpeg", ".txt", ".md"}


@router.post("/ingest", response_model=IngestResponse, tags=["Ingest"])
async def ingest_documents(
    assistant_id: str = Form(...),
    files: Optional[List[UploadFile]] = File(None),
    text: Optional[str] = Form(None),
    url: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Ingest documents into assistant's knowledge base.
    
    Supports:
    - files[]: PDFs, images, text files
    - text: Direct text input
    - url: Fetch content from URL (optional feature)
    """
    # Get assistant config
    assistant = db.query(Assistant).filter(Assistant.id == assistant_id).first()
    if not assistant:
        raise HTTPException(status_code=404, detail="Assistant not found")
    
    all_texts = []
    stats = {"files_processed": 0, "chunks_created": 0, "bytes_processed": 0}
    
    # Process files
    if files:
        for file in files:
            file_ext = "." + file.filename.split(".")[-1].lower() if "." in file.filename else ""
            if file_ext not in ALLOWED_TYPES:
                logger.warning("file_skipped", filename=file.filename, reason="unsupported_type")
                continue
            
            file_bytes = await file.read()
            stats["bytes_processed"] += len(file_bytes)
            
            # Extract text
            text_content = ""
            if file_ext == ".pdf":
                text_content = ocr.extract_from_pdf(file_bytes, use_ocr=assistant.ocr_on)
            elif file_ext in [".png", ".jpg", ".jpeg"]:
                if assistant.ocr_on:
                    text_content = ocr.extract_from_image(file_bytes)
            elif file_ext in [".txt", ".md"]:
                text_content = file_bytes.decode("utf-8", errors="ignore")
            
            if text_content and len(text_content.strip()) > 10:
                all_texts.append((text_content, {"source": file.filename, "type": file_ext}))
                stats["files_processed"] += 1
    
    # Process direct text
    if text and len(text.strip()) > 10:
        all_texts.append((text, {"source": "direct_text", "type": "text"}))
        stats["files_processed"] += 1
    
    # Process URL (optional - basic implementation)
    if url:
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                if response.status_code == 200:
                    url_text = response.text[:50000]  # Limit to 50KB
                    all_texts.append((url_text, {"source": url, "type": "url"}))
                    stats["files_processed"] += 1
        except Exception as e:
            logger.warning("url_fetch_failed", url=url, error=str(e))
    
    if not all_texts:
        raise HTTPException(status_code=400, detail="No valid content to ingest")
    
    # Chunk and embed all texts
    all_chunks = []
    all_embeddings = []
    all_metadatas = []
    
    for text_content, source_meta in all_texts:
        chunks_with_meta = embeddings.chunk_text(
            text_content,
            chunk_size=600,  # Could come from RAGConfig
            overlap=100
        )
        
        for chunk_text, chunk_meta in chunks_with_meta:
            all_chunks.append(chunk_text)
            all_metadatas.append({**source_meta, **chunk_meta})
    
    # Generate embeddings
    if all_chunks:
        all_embeddings = embeddings.embed_batch(all_chunks)
        stats["chunks_created"] = len(all_chunks)
        
        # Store in vector database
        store = get_vector_store(assistant.vector_db, chroma_dir=".chroma")
        collection_name = f"assistant_{assistant_id}"
        
        # Generate IDs
        chunk_ids = [f"{uuid.uuid4().hex[:16]}_{i}" for i in range(len(all_chunks))]
        
        store.add_documents(
            collection=collection_name,
            ids=chunk_ids,
            texts=all_chunks,
            embeddings=all_embeddings,
            metadatas=all_metadatas
        )
        
        logger.info("ingestion_complete", assistant_id=assistant_id, stats=stats)
    
    return IngestResponse(ok=True, stats=stats)

