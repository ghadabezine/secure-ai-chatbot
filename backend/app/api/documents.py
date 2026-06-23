from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.document import UploadResponse
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import append_chunks_to_chroma
from app.utils.file_utils import save_uploaded_pdf, validate_pdf_upload

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    contents = await file.read()
    filename = validate_pdf_upload(file, contents)
    file_path = save_uploaded_pdf(filename, contents)

    try:
        chunks = process_pdf_to_chunks(file_path)
    except Exception as error:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to process PDF: {error}",
        ) from error

    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="No extractable text found in this PDF (it may be a scanned/image-based document).",
        )

    try:
        num_stored = append_chunks_to_chroma(chunks)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to store chunks in ChromaDB: {error}",
        ) from error

    return UploadResponse(
        filename=filename,
        status="processed",
        num_chunks=num_stored,
        message=f"'{filename}' processed into {num_stored} chunks and stored in ChromaDB",
    )
