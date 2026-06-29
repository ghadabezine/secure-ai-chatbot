from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"
SAMPLE_DOCS_PATH = PROJECT_ROOT / "sample_docs"
UPLOAD_DIR = PROJECT_ROOT / "uploaded_docs"
ENV_FILE = PROJECT_ROOT / ".env"

COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
<<<<<<< HEAD

# Reduced from 500 to 200 words for more precise retrieval (Day 1)
DEFAULT_CHUNK_SIZE = 200
DEFAULT_CHUNK_OVERLAP = 50

DEFAULT_TOP_K = 3
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024
=======
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_TOP_K = 3
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
