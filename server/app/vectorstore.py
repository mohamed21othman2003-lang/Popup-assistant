"""Vector store implementations (ChromaDB primary, FAISS optional)."""
import os
from typing import List, Dict, Any
from abc import ABC, abstractmethod
import chromadb
from chromadb.config import Settings as ChromaSettings
import structlog

logger = structlog.get_logger()


class VectorStore(ABC):
    """Abstract vector store interface."""
    
    @abstractmethod
    def add_documents(self, collection: str, ids: List[str], texts: List[str], embeddings: List[List[float]], metadatas: List[dict]):
        """Add documents to collection."""
        pass
    
    @abstractmethod
    def search(self, collection: str, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents."""
        pass
    
    @abstractmethod
    def delete_collection(self, collection: str):
        """Delete entire collection."""
        pass


class ChromaVectorStore(VectorStore):
    """ChromaDB implementation."""
    
    def __init__(self, persist_dir: str = ".chroma"):
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        logger.info("chromadb_initialized", path=persist_dir)
    
    def add_documents(self, collection: str, ids: List[str], texts: List[str], embeddings: List[List[float]], metadatas: List[dict]):
        """Add documents to ChromaDB collection."""
        coll = self.client.get_or_create_collection(
            name=collection,
            metadata={"hnsw:space": "cosine"}
        )
        coll.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)
        logger.info("documents_added", collection=collection, count=len(ids))
    
    def search(self, collection: str, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Search ChromaDB."""
        try:
            coll = self.client.get_collection(name=collection)
        except:
            return []
        
        results = coll.query(query_embeddings=[query_embedding], n_results=top_k)
        
        formatted = []
        if results["documents"] and len(results["documents"]) > 0:
            for i in range(len(results["documents"][0])):
                formatted.append({
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1.0 - results["distances"][0][i] if "distances" in results else 0.0
                })
        
        return formatted
    
    def delete_collection(self, collection: str):
        """Delete collection."""
        try:
            self.client.delete_collection(name=collection)
            logger.info("collection_deleted", collection=collection)
        except:
            pass


# Global store instance
_store = None


def get_vector_store(vector_db: str = "chroma", **kwargs) -> VectorStore:
    """Get vector store instance."""
    global _store
    
    if _store is None:
        if vector_db == "chroma":
            persist_dir = kwargs.get("chroma_dir", ".chroma")
            _store = ChromaVectorStore(persist_dir)
        elif vector_db == "faiss":
            # FAISS implementation would go here (optional)
            raise NotImplementedError("FAISS not implemented. Use chroma or install faiss-cpu.")
        else:
            raise ValueError(f"Unknown vector_db: {vector_db}")
    
    return _store

