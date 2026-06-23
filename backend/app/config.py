from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"
SAMPLE_DOCS_PATH = PROJECT_ROOT / "sample_docs"
ENV_FILE = PROJECT_ROOT / ".env"

COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_TOP_K = 3
