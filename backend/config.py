import os
from dotenv import load_dotenv

# Load key=value pairs from backend/.env into os.environ
load_dotenv()


class Config:
    """Centralized configuration loaded from environment variables."""

    PORT: int = int(os.getenv("PORT", "5003"))
    DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # Split comma-separated origins into a clean list (e.g. ["http://localhost:3003"])
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3003").split(",")
        if origin.strip()
    ]

    # File upload settings
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    # Flask checks MAX_CONTENT_LENGTH automatically and raises HTTP 413 if exceeded
    MAX_CONTENT_LENGTH: int = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    UPLOAD_FOLDER: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), os.getenv("UPLOAD_FOLDER", "uploads"))
    )
    ALLOWED_EXTENSIONS: set[str] = {"pdf"}

    # Chunking settings (character-based)
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))

    # Embedding model (local Sentence Transformers model)
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    # ChromaDB persistent local storage settings
    CHROMA_PERSIST_DIR: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), os.getenv("CHROMA_PERSIST_DIR", "chroma_db"))
    )
    CHROMA_COLLECTION_NAME: str = os.getenv("CHROMA_COLLECTION_NAME", "pdf_chunks")
    DEFAULT_TOP_K: int = int(os.getenv("DEFAULT_TOP_K", "3"))

    # RAG relevance threshold (cosine distance: lower is closer, higher is less relevant)
    MAX_RELEVANCE_DISTANCE: float = float(os.getenv("MAX_RELEVANCE_DISTANCE", "0.75"))
    SHOW_RETRIEVED_CONTEXT: bool = (
        os.getenv("SHOW_RETRIEVED_CONTEXT", "true").lower() == "true"
    )

    # OpenAI-compatible LLM API settings (works with OpenAI, Groq, Gemini compat, Ollama, etc.)
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TIMEOUT_SECONDS: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "30"))
