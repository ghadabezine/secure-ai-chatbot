from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    filename: str
    status: str
    num_chunks: int
    classification: str
    message: str


class DocumentItem(BaseModel):
    filename: str
    chunk_count: int
    classification: str = "internal"


class DocumentListResponse(BaseModel):
    documents: list[DocumentItem]


class DeleteDocumentResponse(BaseModel):
    filename: str
    chunks_removed: int
    message: str
