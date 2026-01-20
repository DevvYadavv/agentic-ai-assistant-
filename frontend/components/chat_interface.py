import streamlit as st
from frontend.utils.session_manager import session_manager
import time

class ChatInterface:
    """Main chat interface component"""
    
    @staticmethod
    def render_messages():
        """Render chat messages"""
        
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]
            
            if role == "user":
                with st.chat_message("user", avatar="👤"):
                    st.markdown(content)
            else:
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(content)
                    
                    # Show metadata if available
                    metadata = message.get("metadata", {})
                    if metadata.get("show_flow"):
                        with st.expander("🔍 View Workflow", expanded=False):
                            from frontend.components.flow_visualizer import flow_visualizer
                            flow_steps = metadata.get("flow_steps", [])
                            flow_visualizer.render_flow(flow_steps)
    
    @staticmethod
    def render_input():
        """Render chat input"""
        
        # Chat input
        user_input = st.chat_input("Ask me anything...", key="chat_input")
        
        return user_input
    
    @staticmethod
    def display_streaming_response(response_generator, flow_steps=None):
        """Display streaming response with typing effect"""
        
        with st.chat_message("assistant", avatar="🤖"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Stream the response
            for chunk in response_generator:
                full_response += chunk
                message_placeholder.markdown(full_response + "▌")
                time.sleep(0.01)  # Slight delay for visual effect
            
            # Final message without cursor
            message_placeholder.markdown(full_response)
            
            # Show workflow if available
            if flow_steps:
                with st.expander("🔍 View Workflow", expanded=False):
                    from frontend.components.flow_visualizer import flow_visualizer
                    flow_visualizer.render_flow(flow_steps)
        
        return full_response
    
    @staticmethod
    def display_welcome():
        """Display welcome message"""
        
        if len(st.session_state.messages) == 0:
            st.markdown("""
            <div style='text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; margin-bottom: 2rem;'>
                <h1 style='color: white; margin-bottom: 0.5rem;'>🤖 Welcome to Agentic AI System</h1>
                <p style='font-size: 1.2rem; color: rgba(255,255,255,0.9); margin: 0;'>
                    Your intelligent assistant powered by multi-agent architecture
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Feature cards
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     padding: 1.5rem; border-radius: 12px; color: white; text-align: center; box-shadow: 0 4px 12px rgba(102,126,234,0.3);'>
                    <h3 style='color: white; margin-bottom: 0.5rem;'>🧠 Multi-Agent</h3>
                    <p style='color: rgba(255,255,255,0.9); margin: 0;'>Intelligent routing & orchestration</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                     padding: 1.5rem; border-radius: 12px; color: white; text-align: center; box-shadow: 0 4px 12px rgba(245,87,108,0.3);'>
                    <h3 style='color: white; margin-bottom: 0.5rem;'>🔍 Smart Retrieval</h3>
                    <p style='color: rgba(255,255,255,0.9); margin: 0;'>HyDE + Vector Search + Caching</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                     padding: 1.5rem; border-radius: 12px; color: white; text-align: center; box-shadow: 0 4px 12px rgba(79,172,254,0.3);'>
                    <h3 style='color: white; margin-bottom: 0.5rem;'>🛠️ Tool Integration</h3>
                    <p style='color: rgba(255,255,255,0.9); margin: 0;'>Wikipedia, GFG & more</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Example queries with better styling
            st.markdown("### 💡 Try asking:")
            
            example_queries = [
                "Who is Albert Einstein?",
                "Explain machine learning algorithms",
                "Write a Python quicksort implementation",
                "What are the latest developments in AI?"
            ]
            
            cols = st.columns(2)
            for i, query in enumerate(example_queries):
                with cols[i % 2]:
                    if st.button(
                        f"💬 {query}", 
                        key=f"example_{i}", 
                        use_container_width=True,
                        type="secondary"
                    ):
                        return query
            
            return None

chat_interface = ChatInterface()