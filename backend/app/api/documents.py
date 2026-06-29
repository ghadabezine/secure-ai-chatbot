from fastapi import APIRouter, File, HTTPException, UploadFile
<<<<<<< HEAD
from pydantic import BaseModel

from app.schemas.document import UploadResponse
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import (
    append_chunks_to_chroma,
    delete_chunks_by_source,
    list_indexed_sources,
)
=======

from app.schemas.document import UploadResponse
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import append_chunks_to_chroma
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
from app.utils.file_utils import save_uploaded_pdf, validate_pdf_upload

router = APIRouter()


<<<<<<< HEAD
class IndexedDocument(BaseModel):
    source: str
    chunk_count: int


class DocumentListResponse(BaseModel):
    documents: list[IndexedDocument]
    total: int


class DeleteResponse(BaseModel):
    filename: str
    chunks_deleted: int
    message: str


=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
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
<<<<<<< HEAD


@router.get("", response_model=DocumentListResponse)
def list_documents():
    """List all documents currently indexed in ChromaDB."""
    try:
        sources = list_indexed_sources()
    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    return DocumentListResponse(
        documents=[
            IndexedDocument(source=s["source"], chunk_count=s["chunk_count"])
            for s in sources
        ],
        total=len(sources),
    )


@router.delete("/{filename}", response_model=DeleteResponse)
def delete_document(filename: str):
    """Remove all chunks of a specific document from ChromaDB."""
    try:
        chunks_deleted = delete_chunks_by_source(filename)
    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    if chunks_deleted == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No chunks found for '{filename}'. Document may not be indexed.",
        )

    return DeleteResponse(
        filename=filename,
        chunks_deleted=chunks_deleted,
        message=f"'{filename}' successfully removed ({chunks_deleted} chunks deleted)",
    )
=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
