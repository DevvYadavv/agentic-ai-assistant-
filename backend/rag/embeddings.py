from sentence_transformers import SentenceTransformer
import numpy as np
from backend.config import Config
from typing import List

class EmbeddingModel:
    """Handles text embeddings using sentence-transformers"""
    
    def __init__(self):
        self.model = SentenceTransformer(Config.EMBEDDING_MODEL)
        
    def embed_text(self, text: str) -> np.ndarray:
        """Generate embedding for a single text"""
        return self.model.encode(text, convert_to_numpy=True)
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for multiple texts"""
        return self.model.encode(texts, convert_to_numpy=True)
    
    def cosine_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """Calculate cosine similarity between two embeddings"""
        return np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
        )

# Global embedding model instance
embedding_model = EmbeddingModel()