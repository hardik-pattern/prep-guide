import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.document import Document
from app.models.processing_job import JobStatus, ProcessingJob


class DocumentResponse(BaseModel):
    id: uuid.UUID
    source: str
    name: str
    file_type: str
    organization_id: str
    profile_id: str
    size_bytes: int
    content_hash: str
    created_at: datetime
    updated_at: datetime
    job_id: uuid.UUID
    job_status: JobStatus

    @classmethod
    def from_document(cls, document: Document, job: ProcessingJob) -> DocumentResponse:
        return cls(
            id=document.id,
            source=document.source,
            name=document.name,
            file_type=document.file_type,
            organization_id=document.organization_id,
            profile_id=document.profile_id,
            size_bytes=document.size_bytes,
            content_hash=document.content_hash,
            created_at=document.created_at,
            updated_at=document.updated_at,
            job_id=job.id,
            job_status=job.status,
        )
