from langchain_groq import ChatGroq
from backend.config import Config
from backend.state import AgentState

class SupervisorAgent:
    """Supervisor agent that routes to appropriate sub-agents"""
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model_name=Config.MODEL_NAME,
            temperature=0.1
        )
    
    def route(self, state: AgentState) -> AgentState:
        """Determine which agent should handle the query next"""
        
        query = state["query"]
        iteration = state.get("iteration", 0)
        max_iterations = state.get("max_iterations", 3)
        
        # Add flow step
        state["flow_steps"].append({
            "agent": "Supervisor",
            "action": "Routing query",
            "status": "active"
        })
        
        # If we've hit max iterations, go to generator
        if iteration >= max_iterations:
            state["next_agent"] = "generator"
            state["flow_steps"][-1]["decision"] = "Max iterations reached → Generator"
            return state
        
        # First check cache
        if iteration == 0:
            state["next_agent"] = "cache"
            state["flow_steps"][-1]["decision"] = "Checking cache first"
            return state
        
        # If cache hit, go to generator
        if state.get("cache_hit", False):
            state["next_agent"] = "generator"
            state["flow_steps"][-1]["decision"] = "Cache hit → Generator"
            return state
        
        # Check if we need tools
        needs_tool = self._needs_external_tool(query)
        
        if needs_tool and not state.get("tool_results"):
            state["next_agent"] = "tool_agent"
            state["flow_steps"][-1]["decision"] = "External knowledge needed → Tools"
        elif not state.get("retrieved_docs") and not state.get("tool_results"):
            state["next_agent"] = "hyde"
            state["flow_steps"][-1]["decision"] = "Need context → HyDE"
        elif state.get("needs_refinement", False):
            state["next_agent"] = "retriever"
            state["flow_steps"][-1]["decision"] = "Refinement needed → Retriever"
        else:
            state["next_agent"] = "generator"
            state["flow_steps"][-1]["decision"] = "Ready to generate"
        
        state["flow_steps"][-1]["status"] = "completed"
        return state
    
    def _needs_external_tool(self, query: str) -> bool:
        """Determine if query needs external tools"""
        query_lower = query.lower()
        
        # Wikipedia indicators
        wiki_keywords = ["who is", "what is", "history of", "biography", "facts about"]
        
        # Programming/GFG indicators
        code_keywords = ["code", "program", "algorithm", "implementation", "example"]
        
        return any(kw in query_lower for kw in wiki_keywords + code_keywords)

supervisor = SupervisorAgent()