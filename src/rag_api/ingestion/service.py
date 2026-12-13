import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID, uuid4

import aiofiles
from fastapi import UploadFile

from rag_api.core.config import Settings

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
    ".csv",
    ".xlsx",
}

# 1MB chunk size
READ_CHUNK_SIZE = 1024*1024

# New class for handling exception, basically custom exception.
class DocumentUploadError(Exception):
    def __init__(self, message : str, status_code : int) -> None:
        super().__init__(message)
        self.status_code = status_code
        
@dataclass(frozen=True, slots=True)
class StoredDocument:
    document_id: UUID
    original_filename: str
    content_type: str
    size_bytes: int
    content_hash: str
    storage_path: Path

# Save uplaoded files locally to be replaced by S3 later.
async def store_upload_locally(file : UploadFile , settings : Settings,) -> StoredDocument :
    if not file.filename :
        raise DocumentUploadError("Filename is required", 400)
    
    # Find the file type.
    extension = Path(file.filename).suffix.lower();
    
    # Check if the file is allowed or not.
    if extension not in ALLOWED_EXTENSIONS :
        raise DocumentUploadError(
            f"Unsupported file extension: {extension}",
            415,
        )
    
    # Make a doc id to store it locally and in postgres.
    document_id = uuid4()
    document_directory = settings.upload_directory / str(document_id)

    partial_path = document_directory / "upload.part"
    final_path = document_directory / f"original{extension}"

    document_directory.mkdir(parents=True, exist_ok=False)

    size_bytes = 0
    hasher = hashlib.sha256()

    try:
        async with aiofiles.open(partial_path, "xb") as destination:
            while chunk := await file.read(READ_CHUNK_SIZE):
                size_bytes += len(chunk)

                if size_bytes > settings.max_upload_size_bytes:
                    raise DocumentUploadError(
                        "File exceeds the upload size limit",
                        413,
                    )

                hasher.update(chunk)
                await destination.write(chunk)

        if size_bytes == 0:
            raise DocumentUploadError("File is empty", 400)

        os.replace(partial_path, final_path)

    except Exception:
        partial_path.unlink(missing_ok=True)

        try:
            document_directory.rmdir()
        except OSError:
            pass

        raise

    finally:
        await file.close()

    return StoredDocument(
        document_id=document_id,
        original_filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=size_bytes,
        content_hash=hasher.hexdigest(),
        storage_path=final_path,
    )