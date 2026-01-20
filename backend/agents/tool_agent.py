from langchain_groq import ChatGroq
from backend.config import Config
from backend.state import AgentState
from backend.tools.wikipedia_tool import wikipedia_tool
from backend.tools.gfg_tool import gfg_tool

class ToolAgent:
    """Agent that uses external tools (Wikipedia, GFG)"""
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model_name=Config.MODEL_NAME,
            temperature=0.1
        )
    
    def use_tools(self, state: AgentState) -> AgentState:
        """Determine and use appropriate tools"""
        
        query = state["query"]
        
        state["flow_steps"].append({
            "agent": "Tool Agent",
            "action": "Using external tools",
            "status": "active"
        })
        
        results = []
        
        # Decide which tools to use
        query_lower = query.lower()
        
        # Wikipedia for factual/biographical queries
        if any(kw in query_lower for kw in ["who is", "what is", "history", "biography", "facts"]):
            wiki_result = self._use_wikipedia(query)
            if wiki_result:
                results.append(wiki_result)
        
        # GFG for programming queries
        if any(kw in query_lower for kw in ["code", "program", "algorithm", "python", "java", "javascript"]):
            gfg_result = self._use_gfg(query)
            if gfg_result:
                results.append(gfg_result)
        
        state["tool_results"] = results
        state["flow_steps"][-1]["status"] = "completed"
        state["flow_steps"][-1]["result"] = f"Used {len(results)} tools"
        
        # Next step is generation
        state["next_agent"] = "generator"
        
        return state
    
    def _use_wikipedia(self, query: str) -> dict:
        """Use Wikipedia tool"""
        try:
            search_result = wikipedia_tool.search(query, limit=1)
            
            if search_result.get("success") and search_result.get("titles"):
                title = search_result["titles"][0]
                summary_result = wikipedia_tool.get_summary(title)
                
                if summary_result.get("success"):
                    return {
                        "tool": "Wikipedia",
                        "content": summary_result.get("summary", ""),
                        "source": title
                    }
        except Exception as e:
            print(f"Wikipedia error: {e}")
        
        return None
    
    def _use_gfg(self, query: str) -> dict:
        """Use GFG tool"""
        try:
            result = gfg_tool.search(query)
            
            if result.get("success"):
                return {
                    "tool": "GeeksforGeeks",
                    "content": result.get("message", ""),
                    "suggestion": result.get("suggestion", "")
                }
        except Exception as e:
            print(f"GFG error: {e}")
        
        return None

tool_agent = ToolAgent()