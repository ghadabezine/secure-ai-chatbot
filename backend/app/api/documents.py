from fastapi import APIRouter, File, HTTPException, UploadFile
 
from app.config import PROJECT_ROOT
from app.schemas.document import UploadResponse
from app.services.pdf_processor import (
    clean_text,
    extract_text_from_pdf,
    split_text_into_chunks,
    store_chunks,
)
 
router = APIRouter()
 
UPLOAD_DIR = PROJECT_ROOT / "uploaded_docs"
UPLOAD_DIR.mkdir(exist_ok=True)
 
 
@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
 
    contents = await file.read()
 
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
 
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as f:
        f.write(contents)
 
    raw_text = extract_text_from_pdf(str(file_path))
    cleaned = clean_text(raw_text)
 
    if not cleaned:
        raise HTTPException(
            status_code=422,
            detail="No extractable text found in this PDF (it may be a scanned/image-based document)",
        )
 
    chunks = split_text_into_chunks(cleaned)
    num_stored = store_chunks(chunks, source=file.filename)
 
    return UploadResponse(
        filename=file.filename,
        status="processed",
        num_chunks=num_stored,
        message=f"'{file.filename}' processed into {num_stored} chunks and stored in ChromaDB",
    )
 