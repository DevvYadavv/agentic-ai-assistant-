from typing import TypedDict, List, Optional, Annotated
from langgraph.graph import add_messages

class AgentState(TypedDict):
    """State object for the agent graph"""
    messages: Annotated[List[dict], add_messages]
    query: str
    hyde_query: Optional[str]
    cached_response: Optional[str]
    cache_hit: bool
    retrieved_docs: List[str]
    tool_results: List[dict]
    generated_response: str
    critique: Optional[str]
    needs_refinement: bool
    next_agent: str
    iteration: int
    max_iterations: int
    flow_steps: List[dict]  # For visualization
    uploaded_files: List[str]
    file_contents: List[str]