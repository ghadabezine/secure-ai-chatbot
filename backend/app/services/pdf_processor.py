"""
PDF processing utilities: extraction, cleaning, chunking, and storage in ChromaDB.
 
This module consolidates the logic that previously lived in the standalone
scripts (test_pdf_extraction.py, chunk_text.py, store_chunks_chroma.py) into
importable functions so the /documents/upload endpoint can call them directly.
 
The original scripts can remain in app/scripts/ for manual testing/debugging -
nothing here removes them.
"""
 
import uuid
 
import chromadb
import fitz  # PyMuPDF
from sentence_transformers import SentenceTransformer
 
from app.config import CHROMA_DB_PATH
 
COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
 
_model = None
 
 
def get_embedding_model() -> SentenceTransformer:
    global _model
 
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
 
    return _model
 
 
def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF, page by page (same logic as test_pdf_extraction.py)."""
    document = fitz.open(pdf_path)
    full_text = ""
 
    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()
        full_text += f"\n\n--- Page {page_number} ---\n"
        full_text += page_text
 
    document.close()
    return full_text
 
 
def clean_text(text: str) -> str:
    """Strip blank lines and collapse whitespace (same logic as chunk_text.py)."""
    lines = text.splitlines()
    cleaned_lines = [line.strip() for line in lines if line.strip()]
    return " ".join(cleaned_lines)
 
 
def split_text_into_chunks(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """Split cleaned text into overlapping word-based chunks (same logic as chunk_text.py)."""
    words = text.split()
    chunks = []
    start = 0
 
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start = end - overlap
 
    return chunks
 
 
def store_chunks(chunks: list[str], source: str) -> int:
    """
    Embed and store chunks in the same ChromaDB collection used by retriever_service.
 
    Each chunk gets a unique ID combining the source filename and a random
    suffix, so uploading the same PDF twice (or different PDFs) never
    collides with existing IDs in the collection.
    """
    if not chunks:
        return 0
 
    model = get_embedding_model()
    client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
 
    ids = [f"{source}_{uuid.uuid4().hex[:8]}_{i + 1}" for i in range(len(chunks))]
    embeddings = [model.encode(chunk).tolist() for chunk in chunks]
    metadatas = [{"source": source, "chunk_number": i + 1} for i in range(len(chunks))]
 
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
 
    return len(chunks)
 