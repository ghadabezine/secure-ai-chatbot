from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"
SAMPLE_DOCS_PATH = PROJECT_ROOT / "sample_docs"
UPLOAD_DIR = PROJECT_ROOT / "uploaded_docs"
ENV_FILE = PROJECT_ROOT / ".env"

COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Smaller chunks for more precise retrieval (colleague tuning)
DEFAULT_CHUNK_SIZE = 200
DEFAULT_CHUNK_OVERLAP = 50

DEFAULT_TOP_K = 3
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024

# Fallback clearance if user record is missing a value
DEFAULT_USER_CLEARANCE = "internal"
DEFAULT_DOCUMENT_CLASSIFICATION = "internal"

# ChromaDB L2 distance: lower = more similar. Filter weak matches above this.
DISTANCE_THRESHOLD = 1.2

# Legacy role map — prefer user.clearance_level from database
ROLE_CLEARANCE_MAP = {
    "employee": "internal",
    "manager": "confidential",
    "admin": "restricted",
}

UPLOAD_ROLES = frozenset({"manager", "admin"})
DASHBOARD_ROLES = frozenset({"manager", "admin"})
