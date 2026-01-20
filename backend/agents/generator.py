from langchain_groq import ChatGroq
from backend.config import Config
from backend.state import AgentState

class GeneratorAgent:
    """Generate final response using retrieved context"""
    
    def __init__(self):
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model_name=Config.MODEL_NAME,
            temperature=0.7,
            streaming=True
        )
    
    def generate(self, state: AgentState) -> AgentState:
        """Generate response based on available context"""
        
        query = state["query"]
        retrieved_docs = state.get("retrieved_docs", [])
        tool_results = state.get("tool_results", [])
        file_contents = state.get("file_contents", [])
        
        state["flow_steps"].append({
            "agent": "Generator",
            "action": "Generating response",
            "status": "active"
        })
        
        # Build context
        context_parts = []
        
        if file_contents:
            context_parts.append("=== Uploaded File Contents ===")
            for content in file_contents[:3]:  # Limit to 3 files
                context_parts.append(content[:2000])  # Limit each file
        
        if retrieved_docs:
            context_parts.append("\n=== Retrieved Documents ===")
            for doc in retrieved_docs[:5]:
                context_parts.append(doc[:500])
        
        if tool_results:
            context_parts.append("\n=== External Tool Results ===")
            for result in tool_results:
                context_parts.append(f"{result.get('tool', 'Tool')}: {result.get('content', '')[:500]}")
        
        context = "\n\n".join(context_parts)
        
        # Create prompt
        if context:
            prompt = f"""You are a helpful AI assistant. Use the following context to answer the user's question.
Be comprehensive, accurate, and cite sources when possible.

Context:
{context}

User Question: {query}

Provide a detailed, well-structured answer:"""
        else:
            prompt = f"""You are a helpful AI assistant. Answer the following question to the best of your ability.

User Question: {query}

Provide a detailed, well-structured answer:"""
        
        try:
            response = self.llm.invoke(prompt)
            generated_response = response.content
            
            state["generated_response"] = generated_response
            state["flow_steps"][-1]["status"] = "completed"
            state["flow_steps"][-1]["result"] = f"Generated {len(generated_response)} chars"
            
        except Exception as e:
            state["generated_response"] = f"Error generating response: {str(e)}"
            state["flow_steps"][-1]["status"] = "error"
            state["flow_steps"][-1]["error"] = str(e)
        
        # Next step is critic
        state["next_agent"] = "critic"
        
        return state
    
    def generate_stream(self, query: str, context: str = ""):
        """Generate streaming response"""
        if context:
            prompt = f"""You are a helpful AI assistant. Use the following context to answer the user's question.

Context:
{context}

User Question: {query}

Provide a detailed answer:"""
        else:
            prompt = f"""You are a helpful AI assistant.

User Question: {query}

Provide a detailed answer:"""
        
        for chunk in self.llm.stream(prompt):
            if hasattr(chunk, 'content'):
                yield chunk.content

generator_agent = GeneratorAgent()