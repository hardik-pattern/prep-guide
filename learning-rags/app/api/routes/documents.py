from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)

from app.api.dependencies import get_current_user, get_document_service
from app.core.security import AuthenticatedUser
from app.schemas.document import DocumentResponse
from app.services.document_service import (
    DocumentService,
    FileTooLargeError,
    InvalidFileContentError,
    UnsupportedFileTypeError,
)
from app.workers.document_processing import process_document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=DocumentResponse)
def upload_document(
    file: Annotated[UploadFile, File()],
    source: Annotated[str, Form(min_length=1, max_length=255)],
    name: Annotated[str, Form(min_length=1, max_length=255)],
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[DocumentService, Depends(get_document_service)],
    background_tasks: BackgroundTasks,
):
    try:
        document, job = service.upload(
            user=user,
            source=source,
            name=name,
            filename=file.filename or "",
            file=file.file,
        )
    except UnsupportedFileTypeError:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Supported types: pdf, doc, docx, txt, csv, xls, xlsx",
        ) from None
    except FileTooLargeError:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File exceeds the upload size limit",
        ) from None
    except InvalidFileContentError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="File is empty or its content does not match its extension",
        ) from None

    background_tasks.add_task(process_document, document.id)
    return DocumentResponse.from_document(document, job)
