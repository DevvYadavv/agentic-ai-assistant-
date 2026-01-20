from backend.config import Config
from backend.state import AgentState
from backend.rag.vector_store import vector_store

class RetrieverAgent:
    """Retrieve relevant documents from vector store"""
    
    def retrieve(self, state: AgentState) -> AgentState:
        """Retrieve documents using HyDE query or original query"""
        
        # Use HyDE query if available, otherwise use original
        search_query = state.get("hyde_query", state["query"])
        
        state["flow_steps"].append({
            "agent": "Retriever",
            "action": "Searching vector store",
            "status": "active"
        })
        
        try:
            # Search vector store
            results = vector_store.search(search_query, k=Config.TOP_K_RESULTS)
            
            # Extract documents
            retrieved_docs = [doc for doc, score, meta in results]
            
            state["retrieved_docs"] = retrieved_docs
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = f"Retrieved {len(retrieved_docs)} documents"
            
        except Exception as e:
            state["retrieved_docs"] = []
            state["flow_steps"][-1]["status"] = "error"
            state["flow_steps"][-1]["error"] = str(e)
        
        # Next step is generation
        state["next_agent"] = "generator"
        
        return state

retriever_agent = RetrieverAgent()