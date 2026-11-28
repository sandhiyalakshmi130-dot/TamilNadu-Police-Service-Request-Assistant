from datetime import datetime
from pydantic import BaseModel, ConfigDict


class KnowledgeChunkCitation(BaseModel):
    chunk_id: int
    document_code: str
    document_title: str
    version: str
    section_ref: str
    content: str
    service_type: str
    language: str


class KnowledgeDocumentResponse(BaseModel):
    id: int
    document_code: str
    title: str
    version: str
    service_type: str
    language: str
    approved_by: str
    approved_at: datetime
    chunk_count: int = 0

    model_config = ConfigDict(from_attributes=True)
