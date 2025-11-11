"""Embedding generation and text chunking."""
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
import structlog

logger = structlog.get_logger()

# Global model cache
_model_cache = {}


def get_model(model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> SentenceTransformer:
    """Get or create embedding model."""
    if model_name not in _model_cache:
        logger.info("loading_embedding_model", model=model_name)
        _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]


def embed_text(text: str, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> List[float]:
    """Generate embedding for text."""
    model = get_model(model_name)
    embedding = model.encode(text, convert_to_tensor=False)
    return embedding.tolist()


def embed_batch(texts: List[str], model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> List[List[float]]:
    """Generate embeddings for multiple texts."""
    model = get_model(model_name)
    embeddings = model.encode(texts, convert_to_tensor=False, show_progress_bar=False)
    return embeddings.tolist()


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[Tuple[str, dict]]:
    """
    Split text into overlapping chunks with metadata.
    
    Returns:
        List of (chunk_text, metadata) tuples
    """
    if not text or len(text) < 10:
        return []
    
    chunks = []
    start = 0
    text_len = len(text)
    chunk_id = 0
    
    while start < text_len:
        end = min(start + chunk_size, text_len)
        
        # Try to break at sentence/word boundary
        if end < text_len:
            for ending in ['. ', '! ', '? ', '\n\n', '\n', ' ']:
                pos = text.rfind(ending, start, end)
                if pos > start:
                    end = pos + len(ending)
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            metadata = {
                "chunk_id": chunk_id,
                "start_pos": start,
                "end_pos": end
            }
            chunks.append((chunk, metadata))
            chunk_id += 1
        
        start = max(start + 1, end - overlap)
    
    logger.info("text_chunked", num_chunks=len(chunks), chunk_size=chunk_size, overlap=overlap)
    return chunks

