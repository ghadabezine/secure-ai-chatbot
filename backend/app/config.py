from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"
SAMPLE_DOCS_PATH = PROJECT_ROOT / "sample_docs"
ENV_FILE = PROJECT_ROOT / ".env"
