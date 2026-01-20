import pickle
import os
from typing import Optional, Dict
from backend.config import Config
from backend.state import AgentState
from backend.rag.embeddings import embedding_model

class CacheAgent:
    """Semantic cache using embeddings (CAG - Cached Answer Generation)"""
    
    def __init__(self):
        self.cache_file = os.path.join(Config.CACHE_DIR, "semantic_cache.pkl")
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict:
        """Load cache from disk"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'rb') as f:
                    return pickle.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        """Save cache to disk"""
        with open(self.cache_file, 'wb') as f:
            pickle.dump(self.cache, f)
    
    def check_cache(self, state: AgentState) -> AgentState:
        """Check if similar query exists in cache"""
        query = state["query"]
        
        state["flow_steps"].append({
            "agent": "Cache",
            "action": "Checking semantic cache",
            "status": "active"
        })
        
        if not self.cache:
            state["cache_hit"] = False
            state["cached_response"] = None
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = "Cache empty"
            return state
        
        # Get query embedding
        query_embedding = embedding_model.embed_text(query)
        
        # Check similarity with cached queries
        best_match = None
        best_similarity = 0.0
        
        for cached_query, cache_data in self.cache.items():
            cached_embedding = cache_data["embedding"]
            similarity = embedding_model.cosine_similarity(query_embedding, cached_embedding)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = cache_data
        
        # If similarity above threshold, use cached response
        if best_similarity >= Config.CACHE_THRESHOLD:
            state["cache_hit"] = True
            state["cached_response"] = best_match["response"]
            state["generated_response"] = best_match["response"]
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = f"Cache hit (similarity: {best_similarity:.2f})"
        else:
            state["cache_hit"] = False
            state["cached_response"] = None
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = f"Cache miss (best: {best_similarity:.2f})"
        
        return state
    
    def update_cache(self, query: str, response: str):
        """Add new query-response pair to cache"""
        query_embedding = embedding_model.embed_text(query)
        
        self.cache[query] = {
            "embedding": query_embedding,
            "response": response
        }
        
        # Keep cache size manageable
        if len(self.cache) > 1000:
            # Remove oldest entries
            keys = list(self.cache.keys())
            for key in keys[:100]:
                del self.cache[key]
        
        self._save_cache()

cache_agent = CacheAgent()