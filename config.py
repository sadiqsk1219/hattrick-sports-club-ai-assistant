from pathlib import Path


# Application settings
APP_TITLE = "Hattrick Sports Club AI Assistant"
APP_ICON = "🏸"


# Folder paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "uploaded_data"
VECTOR_DIR = BASE_DIR / "chroma_db"


# RAG settings
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120
RETRIEVAL_K = 4


# Model settings
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
GROQ_MODEL_NAME = "llama-3.1-8b-instant"


# Chroma settings
CHROMA_COLLECTION_NAME = "sports_club"


# Create required folders automatically
DATA_DIR.mkdir(exist_ok=True)
VECTOR_DIR.mkdir(exist_ok=True)