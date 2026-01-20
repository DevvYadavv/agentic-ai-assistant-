from langchain_groq import ChatGroq
from backend.config import Config
from backend.state import AgentState

class HyDEAgent:
    """Hypothetical Document Embeddings - Generate hypothetical answer for better retrieval"""
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model_name=Config.MODEL_NAME,
            temperature=0.7
        )
    
    def generate_hypothetical(self, state: AgentState) -> AgentState:
        """Generate hypothetical answer to improve retrieval"""
        
        query = state["query"]
        
        state["flow_steps"].append({
            "agent": "HyDE",
            "action": "Generating hypothetical document",
            "status": "active"
        })
        
        prompt = f"""Given the question: "{query}"

Generate a hypothetical, detailed answer that would ideally answer this question. 
This will be used to find similar real documents.

Write a comprehensive answer (2-3 paragraphs) as if you were an expert on this topic.
Do not mention that this is hypothetical - write as if it's factual."""
        
        try:
            response = self.llm.invoke(prompt)
            hyde_query = response.content
            
            state["hyde_query"] = hyde_query
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = f"Generated {len(hyde_query)} chars"
            
        except Exception as e:
            state["hyde_query"] = query  # Fallback to original query
            state["flow_steps"][-1]["status"] = "error"
            state["flow_steps"][-1]["error"] = str(e)
        
        # Next step is retrieval
        state["next_agent"] = "retriever"
        
        return state

hyde_agent = HyDEAgent()