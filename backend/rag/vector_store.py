import faiss
import numpy as np
import pickle
import os
from typing import List, Tuple
from backend.config import Config
from backend.rag.embeddings import embedding_model

class VectorStore:
    """FAISS-based vector store for document retrieval"""
    
    def __init__(self):
        self.dimension = 384  # MiniLM embedding dimension
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self.metadata = []
        self.index_path = os.path.join(Config.VECTOR_STORE_PATH, "faiss.index")
        self.docs_path = os.path.join(Config.VECTOR_STORE_PATH, "documents.pkl")
        self.meta_path = os.path.join(Config.VECTOR_STORE_PATH, "metadata.pkl")
        
        # Load existing index if available
        self.load()
    
    def add_documents(self, documents: List[str], metadata: List[dict] = None):
        """Add documents to the vector store"""
        if not documents:
            return
        
        embeddings = embedding_model.embed_texts(documents)
        self.index.add(embeddings.astype('float32'))
        self.documents.extend(documents)
        
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{}] * len(documents))
        
        self.save()
    
    def search(self, query: str, k: int = 5) -> List[Tuple[str, float, dict]]:
        """Search for similar documents"""
        if self.index.ntotal == 0:
            return []
        
        query_embedding = embedding_model.embed_text(query)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        distances, indices = self.index.search(query_embedding, min(k, self.index.ntotal))
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((
                    self.documents[idx],
                    float(dist),
                    self.metadata[idx] if idx < len(self.metadata) else {}
                ))
        
        return results
    
    def save(self):
        """Save index and documents to disk"""
        faiss.write_index(self.index, self.index_path)
        
        with open(self.docs_path, 'wb') as f:
            pickle.dump(self.documents, f)
        
        with open(self.meta_path, 'wb') as f:
            pickle.dump(self.metadata, f)
    
    def load(self):
        """Load index and documents from disk"""
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
        
        if os.path.exists(self.docs_path):
            with open(self.docs_path, 'rb') as f:
                self.documents = pickle.load(f)
        
        if os.path.exists(self.meta_path):
            with open(self.meta_path, 'rb') as f:
                self.metadata = pickle.load(f)
    
    def clear(self):
        """Clear the vector store"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self.metadata = []
        self.save()

# Global vector store instance
vector_store = VectorStore()