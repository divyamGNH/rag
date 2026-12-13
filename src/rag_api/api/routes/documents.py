from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from rag_api.core.config import Settings, get_settings
from rag_api.ingestion.schemas import DocumentUploadResponse
from rag_api.ingestion.service import (
    DocumentUploadError,
    store_upload_locally,
)

router = APIRouter(prefix="/document", tags=["document"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@router.post("", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(file: Annotated[UploadFile, File(...)], settings : Annotated[Settings, Depends(get_settings)]) -> DocumentUploadResponse :
    try:
        # Call the helper that stores the file locally.
        stored = await store_upload_locally(file, settings)
    except DocumentUploadError as err :
        # Handle error.
        raise HTTPException(err.status_code, detail=str(err)) from err
    
    return DocumentUploadResponse(
        document_id=stored.document_id,
        filename=stored.original_filename,
        content_type=stored.content_type,
        size_bytes=stored.size_bytes,
        content_hash=stored.content_hash,
        status="uploaded",
    )
