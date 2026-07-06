from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.config import DEFAULT_DOCUMENT_CLASSIFICATION, UPLOAD_DIR
from app.dependencies.auth import get_current_user
from app.permissions import can_upload_documents
from app.models.classification import normalize_classification
from app.schemas.document import (
    DeleteDocumentResponse,
    DocumentItem,
    DocumentListResponse,
    UploadResponse,
)
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import (
    append_chunks_to_chroma,
    delete_document_by_source,
    list_indexed_documents,
)
from app.utils.file_utils import save_uploaded_pdf, validate_pdf_upload

router = APIRouter()


def require_upload_permission(current_user: dict):
    if not can_upload_documents(current_user.get("role", "")):
        raise HTTPException(
            status_code=403,
            detail="This action is restricted to Manager or Admin accounts.",
        )


@router.get("", response_model=DocumentListResponse)
def list_documents(current_user: dict = Depends(get_current_user)):
    try:
        documents = list_indexed_documents()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to list documents: {error}",
        ) from error

    return DocumentListResponse(
        documents=[DocumentItem(**doc) for doc in documents]
    )


@router.delete("/{filename}", response_model=DeleteDocumentResponse)
def delete_document(filename: str, current_user: dict = Depends(get_current_user)):
    require_upload_permission(current_user)

    safe_name = Path(filename).name

    if not safe_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF documents can be deleted.")

    try:
        chunks_removed = delete_document_by_source(safe_name)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to delete document: {error}",
        ) from error

    if chunks_removed == 0:
        raise HTTPException(
            status_code=404,
            detail=f"Document '{safe_name}' not found in the index.",
        )

    uploaded_path = UPLOAD_DIR / safe_name
    if uploaded_path.exists():
        uploaded_path.unlink()

    return DeleteDocumentResponse(
        filename=safe_name,
        chunks_removed=chunks_removed,
        message=f"Removed '{safe_name}' ({chunks_removed} chunks) from the index.",
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    classification: str = Form(default=DEFAULT_DOCUMENT_CLASSIFICATION),
    current_user: dict = Depends(get_current_user),
):
    require_upload_permission(current_user)

    try:
        doc_classification = normalize_classification(classification)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    contents = await file.read()
    filename = validate_pdf_upload(file, contents)
    file_path = save_uploaded_pdf(filename, contents)

    try:
        chunks = process_pdf_to_chunks(file_path, classification=doc_classification)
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
        classification=doc_classification,
        message=(
            f"'{filename}' processed into {num_stored} chunks "
            f"with classification '{doc_classification}'."
        ),
    )