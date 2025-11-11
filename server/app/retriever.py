"""Retrieval service for RAG."""
from typing import List, Dict, Any
from app.embeddings import embed_text
from app.vectorstore import get_vector_store
import structlog

logger = structlog.get_logger()


async def retrieve_context(
    assistant_id: str,
    query: str,
    top_k: int = 5,
    vector_db: str = "chroma",
    **kwargs
) -> List[Dict[str, Any]]:
    """
    Retrieve relevant context chunks for a query.
    
    Args:
        assistant_id: Assistant identifier (used as collection name)
        query: User query text
        top_k: Number of results to return
        vector_db: Vector database to use
        **kwargs: Additional args (e.g., chroma_dir)
    
    Returns:
        List of dicts with text, metadata, score
    """
    # Generate query embedding
    query_embedding = embed_text(query)
    
    # Search vector store
    store = get_vector_store(vector_db, **kwargs)
    collection_name = f"assistant_{assistant_id}"
    results = store.search(collection_name, query_embedding, top_k=top_k)
    
    logger.info("context_retrieved", assistant_id=assistant_id, num_results=len(results), top_k=top_k)
    
    return results

