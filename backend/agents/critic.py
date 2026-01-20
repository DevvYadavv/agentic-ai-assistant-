from langchain_groq import ChatGroq
from backend.config import Config
from backend.state import AgentState

class CriticAgent:
    """Critique and evaluate generated responses"""
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model_name=Config.MODEL_NAME,
            temperature=0.3
        )
    
    def critique(self, state: AgentState) -> AgentState:
        """Evaluate the generated response"""
        
        query = state["query"]
        response = state.get("generated_response", "")
        
        state["flow_steps"].append({
            "agent": "Critic",
            "action": "Evaluating response quality",
            "status": "active"
        })
        
        prompt = f"""Evaluate the following response to the user's question.

User Question: {query}

Generated Response: {response}

Evaluate on these criteria:
1. Relevance - Does it answer the question?
2. Completeness - Is it comprehensive enough?
3. Accuracy - Does it seem factually correct?
4. Clarity - Is it well-structured and clear?

Respond with:
- "GOOD" if the response is satisfactory
- "NEEDS_REFINEMENT" if it needs improvement, followed by specific suggestions

Format: [GOOD/NEEDS_REFINEMENT]: explanation"""
        
        try:
            critique_response = self.llm.invoke(prompt)
            critique = critique_response.content
            
            state["critique"] = critique
            
            # Determine if refinement is needed
            if "NEEDS_REFINEMENT" in critique.upper():
                state["needs_refinement"] = True
                state["iteration"] = state.get("iteration", 0) + 1
                state["flow_steps"][-1]["status"] = "completed"
                state["flow_steps"][-1]["result"] = "Needs refinement"
            else:
                state["needs_refinement"] = False
                state["flow_steps"][-1]["status"] = "completed"
                state["flow_steps"][-1]["result"] = "Response approved"
            
        except Exception as e:
            state["critique"] = "Critique failed"
            state["needs_refinement"] = False
            state["flow_steps"][-1]["status"] = "error"
            state["flow_steps"][-1]["error"] = str(e)
        
        # Determine next step
        if state.get("needs_refinement") and state.get("iteration", 0) < state.get("max_iterations", 3):
            state["next_agent"] = "supervisor"
        else:
            state["next_agent"] = "END"
        
        return state

critic_agent = CriticAgent()