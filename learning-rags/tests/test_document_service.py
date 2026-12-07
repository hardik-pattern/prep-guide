import io
from unittest.mock import MagicMock

import pytest

from app.core.security import AuthenticatedUser
from app.services.document_service import DocumentService


def test_storage_file_is_removed_when_the_database_commit_fails():
    session = MagicMock()
    session.commit.side_effect = RuntimeError("database unavailable")
    storage = MagicMock()
    service = DocumentService(session, storage, max_upload_size_bytes=1024)

    with pytest.raises(RuntimeError):
        service.upload(
            user=AuthenticatedUser(user_id="u", organization_id="o", profile_id="p"),
            source="upload",
            name="Doc",
            filename="doc.txt",
            file=io.BytesIO(b"hello"),
        )

    saved_key = storage.save.call_args.args[0]
    storage.delete.assert_called_once_with(saved_key)
    session.rollback.assert_called_once()
