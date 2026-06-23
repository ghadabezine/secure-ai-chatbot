from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.config import MAX_UPLOAD_SIZE_BYTES, UPLOAD_DIR


def ensure_upload_dir() -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    return UPLOAD_DIR


def validate_pdf_upload(file: UploadFile, contents: bytes) -> str:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    filename = Path(file.filename).name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(contents) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum size of {MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    return filename


def save_uploaded_pdf(filename: str, contents: bytes) -> Path:
    upload_dir = ensure_upload_dir()
    file_path = upload_dir / filename

    with file_path.open("wb") as file:
        file.write(contents)

    return file_path
