import streamlit as st
from backend.rag.vector_store import vector_store
from backend.rag.document_processor import DocumentProcessor
from backend.config import Config
from frontend.utils.session_manager import session_manager
import os

class Sidebar:
    """Sidebar component for settings and file upload"""
    
    @staticmethod
    def render():
        """Render the sidebar"""
        
        with st.sidebar:
            # Modern header with gradient
            st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                 padding: 1.5rem; border-radius: 12px; margin-bottom: 1.5rem; text-align: center;'>
                <h2 style='color: white; margin: 0; font-size: 1.8rem;'>🤖 Agentic AI</h2>
                <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0; font-size: 0.9rem;'>
                    Multi-Agent System
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # System Status Section
            st.markdown("### 📊 System Status")
            
            col1, col2 = st.columns(2)
            
            # Vector store stats
            doc_count = vector_store.index.ntotal if hasattr(vector_store, 'index') else 0
            
            with col1:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     padding: 1rem; border-radius: 10px; text-align: center;'>
                    <div style='color: white; font-size: 2rem; font-weight: bold;'>{doc_count}</div>
                    <div style='color: rgba(255,255,255,0.9); font-size: 0.8rem;'>Documents</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Message count
            msg_count = session_manager.get_message_count()
            
            with col2:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                     padding: 1rem; border-radius: 10px; text-align: center;'>
                    <div style='color: white; font-size: 2rem; font-weight: bold;'>{msg_count}</div>
                    <div style='color: rgba(255,255,255,0.9); font-size: 0.8rem;'>Messages</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # File Upload Section
            with st.expander("📁 Upload Documents", expanded=False):
                st.markdown("Upload files to enhance the AI's knowledge base")
                
                uploaded_files = st.file_uploader(
                    "Choose files",
                    type=['txt', 'pdf', 'docx'],
                    accept_multiple_files=True,
                    help="Supported: TXT, PDF, DOCX (max 200MB each)",
                    label_visibility="collapsed"
                )
                
                if uploaded_files:
                    st.info(f"📎 {len(uploaded_files)} file(s) selected")
                    
                    if st.button("🚀 Process & Index", type="primary", use_container_width=True):
                        Sidebar._process_uploaded_files(uploaded_files)
            
            st.markdown("---")
            
            # Settings Section
            with st.expander("⚙️ Model Settings", expanded=False):
                # Model selection
                model_options = [
                    "llama-3.3-70b-versatile",
                    "llama-3.1-70b-versatile", 
                    "llama-3.1-8b-instant",
                    "mixtral-8x7b-32768",
                    "gemma2-9b-it"
                ]
                
                selected_model = st.selectbox(
                    "🤖 Model",
                    model_options,
                    index=0,
                    help="Select the LLM model"
                )
                
                Config.MODEL_NAME = selected_model
                
                # Temperature
                temperature = st.slider(
                    "🌡️ Temperature",
                    min_value=0.0,
                    max_value=1.0,
                    value=0.7,
                    step=0.1,
                    help="Higher = more creative, Lower = more focused"
                )
                
                # Cache threshold
                cache_threshold = st.slider(
                    "💾 Cache Threshold",
                    min_value=0.5,
                    max_value=1.0,
                    value=Config.CACHE_THRESHOLD,
                    step=0.05,
                    help="Minimum similarity for cache hit"
                )
                
                Config.CACHE_THRESHOLD = cache_threshold
                
                st.caption("⚡ Changes apply immediately")
            
            st.markdown("---")
            
            # Actions Section
            st.markdown("### 🔧 Quick Actions")
            
            # Clear chat
            if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
                session_manager.clear_chat()
                st.success("✅ Chat cleared!")
                st.rerun()
            
            # Export chat
            if st.button("💾 Export Chat", use_container_width=True, type="secondary"):
                chat_json = session_manager.export_chat()
                st.download_button(
                    "⬇️ Download JSON",
                    chat_json,
                    file_name=f"chat_{st.session_state.conversation_id}.json",
                    mime="application/json",
                    use_container_width=True
                )
            
            # Clear vector store
            if st.button("🔄 Clear Knowledge Base", use_container_width=True, type="secondary"):
                if st.session_state.get('confirm_clear', False):
                    vector_store.clear()
                    st.success("✅ Knowledge base cleared!")
                    st.session_state.confirm_clear = False
                    st.rerun()
                else:
                    st.session_state.confirm_clear = True
                    st.warning("⚠️ Click again to confirm")
            
            st.markdown("---")
            
            # Info Section
            with st.expander("ℹ️ About System", expanded=False):
                st.markdown("""
                **🚀 Features**
                - 🧠 7 Specialized Agents
                - 🔍 HyDE Retrieval
                - 💾 Semantic Caching
                - 🛠️ Tool Integration
                - 📊 Flow Visualization
                - 📁 Document Processing
                
                **🔗 Powered By**
                - LangGraph
                - Groq AI
                - FAISS
                - Streamlit
                
                **📚 Version**: 1.0.0
                """)
                
                st.markdown("---")
                st.caption("Built for Final Year Project")
            
            # Footer
            st.markdown("<br>" * 2, unsafe_allow_html=True)
            st.markdown("""
            <div style='text-align: center; padding: 1rem; background: #f8f9fa; border-radius: 10px;'>
                <div style='color: #6c757d; font-size: 0.75rem;'>
                    Made with ❤️ using<br>
                    <strong>LangGraph + Groq + Streamlit</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    @staticmethod
    def _process_uploaded_files(uploaded_files):
        """Process and index uploaded files"""
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        total_files = len(uploaded_files)
        processed_chunks = []
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Processing {uploaded_file.name}...")
            
            # Save file temporarily
            temp_path = os.path.join(Config.DOCUMENTS_DIR, uploaded_file.name)
            with open(temp_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            # Process file
            text = DocumentProcessor.process_file(temp_path)
            
            if text:
                # Chunk text
                chunks = DocumentProcessor.chunk_text(
                    text,
                    chunk_size=Config.CHUNK_SIZE,
                    overlap=Config.CHUNK_OVERLAP
                )
                
                # Prepare metadata
                metadata = [{"source": uploaded_file.name, "chunk": j} for j in range(len(chunks))]
                
                processed_chunks.extend(chunks)
                
                # Add to session for current query context
                st.session_state.uploaded_files_content.append(text[:5000])  # First 5000 chars
            
            progress_bar.progress((i + 1) / total_files)
        
        # Index all chunks at once
        if processed_chunks:
            status_text.text("Indexing documents...")
            vector_store.add_documents(processed_chunks, metadata)
            status_text.empty()
            progress_bar.empty()
            st.success(f"✅ Processed and indexed {total_files} files ({len(processed_chunks)} chunks)")
        else:
            status_text.empty()
            progress_bar.empty()
            st.warning("No text content found in uploaded files")

sidebar = Sidebar()