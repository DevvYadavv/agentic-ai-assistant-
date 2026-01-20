import streamlit as st
from datetime import datetime
import json

class SessionManager:
    """Manage Streamlit session state"""
    
    @staticmethod
    def initialize():
        """Initialize session state variables"""
        
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        if "current_flow" not in st.session_state:
            st.session_state.current_flow = []
        
        if "uploaded_files_content" not in st.session_state:
            st.session_state.uploaded_files_content = []
        
        if "conversation_id" not in st.session_state:
            st.session_state.conversation_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    @staticmethod
    def add_message(role: str, content: str, metadata: dict = None):
        """Add a message to the chat"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        st.session_state.messages.append(message)
    
    @staticmethod
    def clear_chat():
        """Clear chat history"""
        st.session_state.messages = []
        st.session_state.current_flow = []
        st.session_state.uploaded_files_content = []
        st.session_state.conversation_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    @staticmethod
    def export_chat():
        """Export chat history as JSON"""
        export_data = {
            "conversation_id": st.session_state.conversation_id,
            "messages": st.session_state.messages,
            "exported_at": datetime.now().isoformat()
        }
        return json.dumps(export_data, indent=2)
    
    @staticmethod
    def get_message_count():
        """Get total message count"""
        return len(st.session_state.messages)

session_manager = SessionManager()