from uuid import UUID
from pydantic import BaseModel

class DocumentUploadResponse(BaseModel):
    document_id: UUID
    filename: str
    content_type: str
    size_bytes: int
    content_hash: str
    status: str
