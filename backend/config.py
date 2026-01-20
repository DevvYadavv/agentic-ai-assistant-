import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    
    # Model Configuration
    MODEL_NAME = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Agent Configuration
    CACHE_THRESHOLD = float(os.getenv("CACHE_THRESHOLD", "0.85"))
    MAX_HISTORY_LENGTH = int(os.getenv("MAX_HISTORY_LENGTH", "50"))
    
    # RAG Configuration
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K_RESULTS = 5
    
    # Paths
    DATA_DIR = "data"
    DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")
    CACHE_DIR = os.path.join(DATA_DIR, "cache")
    VECTOR_STORE_PATH = os.path.join(DATA_DIR, "vector_store")
    
    # Create directories if they don't exist
    @staticmethod
    def init_directories():
        os.makedirs(Config.DATA_DIR, exist_ok=True)
        os.makedirs(Config.DOCUMENTS_DIR, exist_ok=True)
        os.makedirs(Config.CACHE_DIR, exist_ok=True)
        os.makedirs(Config.VECTOR_STORE_PATH, exist_ok=True)
    
    @staticmethod
    def validate_api_key():
        """Validate that API key exists and has correct format"""
        if not Config.GROQ_API_KEY:
            return False, "GROQ_API_KEY not found in .env file"
        
        if not Config.GROQ_API_KEY.startswith("gsk_"):
            return False, "GROQ_API_KEY should start with 'gsk_'"
        
        if len(Config.GROQ_API_KEY) < 20:
            return False, "GROQ_API_KEY seems too short"
        
        return True, "API key format looks correct"

# Initialize directories
Config.init_directories()