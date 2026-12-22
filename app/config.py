
import os
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# SQLite configuration
DATABASE_PATH = os.getenv(
    "RAG_DATABASE_PATH",
    str(DATA_DIR / "ragshield.db")
)

# Qdrant configuration
QDRANT_PATH = os.getenv(
    "RAG_QDRANT_PATH",
    str(DATA_DIR / "qdrant")
)

COLLECTION_NAME = "documents"

# Embedding configuration
EMBEDDING_DIMENSION = 384

# Retrieval configuration
SIMILARITY_THRESHOLD = float(
    os.getenv("RAG_SIMILARITY_THRESHOLD", "0.4")
)

RETRIEVAL_LIMIT = int(
    os.getenv("RAG_RETRIEVAL_LIMIT", "3")
)

# Password security
HASH_ITERATIONS = 600_000

# Rate limiting configuration
RATE_LIMIT_WINDOW = 60

AUTH_RATE_LIMIT = 60
FAILED_AUTH_RATE_LIMIT = 5
ASK_RATE_LIMIT = 10
SEARCH_RATE_LIMIT = 30
AUDIT_RATE_LIMIT = 20

# API configuration
API_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8000"
)

