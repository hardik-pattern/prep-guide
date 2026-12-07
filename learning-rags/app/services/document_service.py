import hashlib
import uuid
from typing import BinaryIO

from sqlalchemy.orm import Session

from app.core.security import AuthenticatedUser
from app.models.document import Document
from app.models.processing_job import JobType, ProcessingJob
from app.services.file_types import content_matches_file_type, file_type_from_filename
from app.services.storage import FileStorage


class UnsupportedFileTypeError(Exception):
    pass


class FileTooLargeError(Exception):
    pass


class InvalidFileContentError(Exception):
    pass


class DocumentService:
    def __init__(
        self, session: Session, storage: FileStorage, max_upload_size_bytes: int
    ) -> None:
        self._session = session
        self._storage = storage
        self._max_upload_size_bytes = max_upload_size_bytes

    def upload(
        self,
        *,
        user: AuthenticatedUser,
        source: str,
        name: str,
        filename: str,
        file: BinaryIO,
    ) -> tuple[Document, ProcessingJob]:
        file_type = file_type_from_filename(filename)
        if file_type is None:
            raise UnsupportedFileTypeError(filename)

        content = self._read_within_limit(file)
        if not content or not content_matches_file_type(content, file_type):
            raise InvalidFileContentError(filename)

        document_id = uuid.uuid4()
        storage_key = (
            f"{user.organization_id}/{user.profile_id}/{document_id}.{file_type}"
        )
        self._storage.save(storage_key, content)

        document = Document(
            id=document_id,
            source=source,
            name=name,
            file_type=file_type,
            organization_id=user.organization_id,
            profile_id=user.profile_id,
            size_bytes=len(content),
            content_hash=hashlib.sha256(content).hexdigest(),
            storage_path=storage_key,
        )
        job = ProcessingJob(
            document_id=document_id, job_type=JobType.DOCUMENT_PROCESSING
        )
        try:
            self._session.add_all([document, job])
            self._session.commit()
        except Exception:
            self._session.rollback()
            self._storage.delete(storage_key)
            raise
        return document, job

    def _read_within_limit(self, file: BinaryIO) -> bytes:
        content = file.read(self._max_upload_size_bytes + 1)
        if len(content) > self._max_upload_size_bytes:
            raise FileTooLargeError()
        return content
