from langgraph.graph import StateGraph, END
from backend.state import AgentState
from backend.agents.supervisor import supervisor
from backend.agents.cache import cache_agent
from backend.agents.hyde import hyde_agent
from backend.agents.retriever import retriever_agent
from backend.agents.tool_agent import tool_agent
from backend.agents.generator import generator_agent
from backend.agents.critic import critic_agent

class AgentGraph:
    """LangGraph-based agent orchestration"""
    
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the agent workflow graph"""
        
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("supervisor", supervisor.route)
        workflow.add_node("cache", cache_agent.check_cache)
        workflow.add_node("hyde", hyde_agent.generate_hypothetical)
        workflow.add_node("retriever", retriever_agent.retrieve)
        workflow.add_node("tool_agent", tool_agent.use_tools)
        workflow.add_node("generator", generator_agent.generate)
        workflow.add_node("critic", critic_agent.critique)
        
        # Define routing logic
        def route_supervisor(state):
            return state["next_agent"]
        
        # Set entry point
        workflow.set_entry_point("supervisor")
        
        # Add conditional edges from supervisor
        workflow.add_conditional_edges(
            "supervisor",
            route_supervisor,
            {
                "cache": "cache",
                "hyde": "hyde",
                "retriever": "retriever",
                "tool_agent": "tool_agent",
                "generator": "generator",
                END: END
            }
        )
        
        # Cache -> Supervisor
        workflow.add_edge("cache", "supervisor")
        
        # HyDE -> Retriever
        workflow.add_edge("hyde", "retriever")
        
        # Retriever -> Generator
        workflow.add_edge("retriever", "generator")
        
        # Tool Agent -> Generator
        workflow.add_edge("tool_agent", "generator")
        
        # Generator -> Critic
        workflow.add_edge("generator", "critic")
        
        # Critic -> Supervisor or END
        def route_critic(state):
            return state["next_agent"]
        
        workflow.add_conditional_edges(
            "critic",
            route_critic,
            {
                "supervisor": "supervisor",
                END: END
            }
        )
        
        return workflow.compile()
    
    def run(self, query: str, uploaded_files: list = None, file_contents: list = None):
        """Run the agent graph with a query"""
        
        # Initialize state
        initial_state = {
            "messages": [],
            "query": query,
            "hyde_query": None,
            "cached_response": None,
            "cache_hit": False,
            "retrieved_docs": [],
            "tool_results": [],
            "generated_response": "",
            "critique": None,
            "needs_refinement": False,
            "next_agent": "supervisor",
            "iteration": 0,
            "max_iterations": 2,
            "flow_steps": [],
            "uploaded_files": uploaded_files or [],
            "file_contents": file_contents or []
        }
        
        # Run the graph
        result = self.graph.invoke(initial_state)
        
        return result

# Global graph instance
agent_graph = AgentGraph()