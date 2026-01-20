import streamlit as st
import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.graph import agent_graph
from backend.agents.generator import generator_agent
from backend.agents.cache import cache_agent
from backend.config import Config
from frontend.components.sidebar import sidebar
from frontend.components.chat_interface import chat_interface
from frontend.utils.session_manager import session_manager

# Page configuration
st.set_page_config(
    page_title="Agentic AI System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Fixed contrast and visibility
st.markdown("""
<style>
    /* Main container - Clean white background */
    .main {
        background-color: #ffffff;
    }
    
    /* App container */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Chat messages */
    .stChatMessage {
        background-color: #f8f9fa;
        border-radius: 12px;
        padding: 1.2rem;
        margin: 0.8rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        border: 1px solid #e9ecef;
    }
    
    /* User messages */
    [data-testid="stChatMessageContent"] {
        color: #212529;
    }
    
    /* Input box - Make it visible */
    .stChatInputContainer {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 0.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border: 2px solid #667eea;
    }
    
    .stChatInputContainer input {
        color: #212529 !important;
        background-color: #ffffff !important;
    }
    
    /* Buttons */
    .stButton button {
        border-radius: 8px;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #667eea;
        font-weight: 700;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #212529;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        border-radius: 8px;
        font-weight: 600;
        color: #212529;
    }
    
    /* File uploader */
    [data-testid="stFileUploadDropzone"] {
        background-color: #ffffff;
        border: 2px dashed #667eea;
        border-radius: 8px;
    }
    
    /* Progress bars */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #764ba2;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Initialize session
    session_manager.initialize()
    
    # Render sidebar
    sidebar.render()
    
    # Main content area
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0; margin-bottom: 1rem;'>
        <h1 style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   -webkit-background-clip: text; 
                   -webkit-text-fill-color: transparent; 
                   background-clip: text;
                   font-size: 2.5rem;
                   font-weight: 800;
                   margin-bottom: 0.5rem;'>
            🤖 Agentic AI Assistant
        </h1>
        <p style='color: #6c757d; font-size: 1.1rem; margin: 0;'>
            Powered by Multi-Agent Architecture + LangGraph + Groq
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # Display welcome or messages
    example_query = chat_interface.display_welcome()
    chat_interface.render_messages()
    
    # Handle example query click
    if example_query:
        user_input = example_query
    else:
        user_input = chat_interface.render_input()
    
    # Process user input
    if user_input:
        # Add user message
        session_manager.add_message("user", user_input)
        
        # Display user message immediately
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_input)
        
        # Get file contents if any
        file_contents = st.session_state.get("uploaded_files_content", [])
        
        # Process and generate response
        try:
            # Quick cache check
            from backend.agents.cache import cache_agent
            from backend.rag.embeddings import embedding_model
            
            query_embedding = embedding_model.embed_text(user_input)
            cached_result = None
            
            # Check cache
            for cached_query, cache_data in cache_agent.cache.items():
                try:
                    similarity = embedding_model.cosine_similarity(
                        query_embedding, 
                        cache_data["embedding"]
                    )
                    if similarity >= Config.CACHE_THRESHOLD:
                        cached_result = cache_data["response"]
                        break
                except:
                    continue
            
            if cached_result:
                # Use cached response
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(cached_result)
                    st.caption("💾 Response from cache")
                
                session_manager.add_message("assistant", cached_result, {
                    "cached": True
                })
            else:
                # Build context from vector store and files
                from backend.rag.vector_store import vector_store
                
                context_parts = []
                
                if file_contents:
                    context_parts.append("=== Uploaded Documents ===")
                    context_parts.extend(file_contents[:2])
                
                # Quick retrieval
                try:
                    results = vector_store.search(user_input, k=3)
                    if results:
                        context_parts.append("\n=== Knowledge Base ===")
                        for doc, score, meta in results[:3]:
                            context_parts.append(doc[:300])
                except:
                    pass  # No documents indexed yet
                
                context = "\n\n".join(context_parts)
                
                # Stream response
                with st.chat_message("assistant", avatar="🤖"):
                    message_placeholder = st.empty()
                    full_response = ""
                    
                    # Generate streaming response
                    for chunk in generator_agent.generate_stream(user_input, context):
                        full_response += chunk
                        message_placeholder.markdown(full_response + "▌")
                    
                    # Final message without cursor
                    message_placeholder.markdown(full_response)
                
                # Cache the response
                try:
                    cache_agent.update_cache(user_input, full_response)
                except:
                    pass
                
                session_manager.add_message("assistant", full_response, {
                    "cached": False
                })
            
        except Exception as e:
            with st.chat_message("assistant", avatar="🤖"):
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Troubleshooting tips:")
                st.markdown("""
                1. Check your GROQ_API_KEY in the .env file
                2. Make sure your API key is valid
                3. Check your internet connection
                4. Try with a simpler question first
                """)
                
                # Show detailed error in expander
                with st.expander("🔍 Technical Details"):
                    st.code(str(e))
        
        # Rerun to update chat
        st.rerun()

if __name__ == "__main__":
    # Check for API key
    is_valid, message = Config.validate_api_key()
    
    if not is_valid:
        st.error(f"⚠️ API Key Error: {message}")
        st.info("📝 Setup Instructions:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Step 1: Get Groq API Key**
            1. Visit [console.groq.com](https://console.groq.com/)
            2. Sign up or log in
            3. Go to API Keys
            4. Create new API key
            5. Copy the key (starts with `gsk_`)
            """)
        
        with col2:
            st.markdown("""
            **Step 2: Create .env File**
            
            Create a file named `.env` in your project root:
            """)
            st.code("""GROQ_API_KEY=gsk_your_actual_key_here
MODEL_NAME=llama3-70b-8192
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CACHE_THRESHOLD=0.85""", language="bash")
        
        st.warning("⚠️ After creating the .env file, restart the application!")
        st.stop()
    else:
        # Show success message briefly
        with st.sidebar:
            st.success(f"✅ {message}")
    
    main()