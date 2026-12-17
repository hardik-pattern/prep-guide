import hashlib
import uuid
from datetime import timedelta

import pytest

from app.models.processing_job import JobStatus, JobType, ProcessingJob
from tests.conftest import build_token

PDF_BYTES = b"%PDF-1.7 sample"
DOCX_BYTES = b"PK\x03\x04 sample"
OLE_BYTES = bytes.fromhex("D0CF11E0A1B11AE1") + b" sample"


def upload(
    client,
    headers,
    *,
    filename="report.pdf",
    content=PDF_BYTES,
    source="manual",
    name="Report",
    **extra,
):
    return client.post(
        "/documents",
        headers=headers,
        data={"source": source, "name": name, **extra},
        files={"file": (filename, content)},
    )


@pytest.mark.parametrize(
    ("filename", "content", "expected_type"),
    [
        ("a.pdf", PDF_BYTES, "pdf"),
        ("a.docx", DOCX_BYTES, "docx"),
        ("a.doc", OLE_BYTES, "doc"),
        ("a.txt", b"plain text", "txt"),
        ("a.csv", b"a,b\n1,2\n", "csv"),
        ("a.xls", OLE_BYTES, "xls"),
        ("a.xlsx", DOCX_BYTES, "xlsx"),
    ],
)
def test_upload_accepts_each_supported_type(
    client, auth_headers, filename, content, expected_type
):
    response = upload(client, auth_headers, filename=filename, content=content)

    assert response.status_code == 201
    assert response.json()["file_type"] == expected_type


def test_upload_stores_metadata_and_file(client, auth_headers, storage_root):
    response = upload(client, auth_headers, source="zendesk", name="Returns policy")

    body = response.json()
    assert response.status_code == 201
    assert body["source"] == "zendesk"
    assert body["name"] == "Returns policy"
    assert body["size_bytes"] == len(PDF_BYTES)
    assert body["content_hash"] == hashlib.sha256(PDF_BYTES).hexdigest()
    assert body["created_at"] and body["updated_at"]
    assert "storage_path" not in body
    stored_files = [path for path in storage_root.rglob("*") if path.is_file()]
    assert [path.read_bytes() for path in stored_files] == [PDF_BYTES]


def test_tenant_comes_from_token_not_from_form_fields(client, auth_headers):
    response = upload(
        client,
        auth_headers,
        organization_id="attacker-org",
        profile_id="attacker-profile",
    )

    assert response.json()["organization_id"] == "org-1"
    assert response.json()["profile_id"] == "profile-1"


def test_client_filename_cannot_influence_storage_location(
    client, auth_headers, storage_root
):
    response = upload(client, auth_headers, filename="../../escape.pdf")

    assert response.status_code == 201
    assert [path for path in storage_root.rglob("*") if path.is_file()]
    assert not (storage_root.parent.parent / "escape.pdf").exists()


def test_unsupported_extension_is_rejected(client, auth_headers):
    response = upload(client, auth_headers, filename="tool.exe", content=b"data")

    assert response.status_code == 415


def test_content_not_matching_extension_is_rejected(client, auth_headers):
    response = upload(
        client, auth_headers, filename="fake.pdf", content=b"MZ not a pdf"
    )

    assert response.status_code == 422


def test_empty_file_is_rejected(client, auth_headers):
    response = upload(client, auth_headers, filename="empty.txt", content=b"")

    assert response.status_code == 422


def test_file_over_size_limit_is_rejected_and_not_stored(
    client, auth_headers, storage_root
):
    response = upload(client, auth_headers, filename="big.txt", content=b"x" * 1025)

    assert response.status_code == 413
    assert not storage_root.exists()


@pytest.mark.parametrize("missing_field", ["source", "name"])
def test_missing_required_form_field_is_rejected(client, auth_headers, missing_field):
    form = {"source": "manual", "name": "Report"}
    del form[missing_field]

    response = client.post(
        "/documents",
        headers=auth_headers,
        data=form,
        files={"file": ("a.pdf", PDF_BYTES)},
    )

    assert response.status_code == 422


def test_missing_file_is_rejected(client, auth_headers):
    response = client.post(
        "/documents", headers=auth_headers, data={"source": "manual", "name": "Report"}
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Bearer not-a-jwt"},
        {
            "Authorization": f"Bearer {build_token(secret='another-secret-that-is-long-enough!!')}"
        },
        {"Authorization": f"Bearer {build_token(expires_in=timedelta(hours=-1))}"},
        {"Authorization": f"Bearer {build_token(organization_id=None)}"},
        {"Authorization": f"Bearer {build_token(profile_id=None)}"},
    ],
    ids=[
        "no-token",
        "malformed",
        "wrong-secret",
        "expired",
        "missing-org",
        "missing-profile",
    ],
)
def test_invalid_authentication_is_rejected(client, headers):
    response = upload(client, headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_successful_upload_schedules_document_processing(
    client, auth_headers, monkeypatch
):
    scheduled_document_ids = []
    monkeypatch.setattr(
        "app.api.routes.documents.process_document",
        lambda document_id: scheduled_document_ids.append(document_id),
    )

    response = upload(client, auth_headers)

    assert response.status_code == 201
    assert [str(document_id) for document_id in scheduled_document_ids] == [
        response.json()["id"]
    ]


def test_rejected_upload_does_not_schedule_document_processing(
    client, auth_headers, monkeypatch
):
    scheduled_document_ids = []
    monkeypatch.setattr(
        "app.api.routes.documents.process_document",
        lambda document_id: scheduled_document_ids.append(document_id),
    )

    response = upload(client, auth_headers, filename="tool.exe", content=b"data")

    assert response.status_code == 415
    assert scheduled_document_ids == []


def test_upload_returns_job_id_of_a_pending_processing_job(
    client, auth_headers, db_session
):
    response = upload(client, auth_headers)

    job = db_session.get(ProcessingJob, uuid.UUID(response.json()["job_id"]))
    assert job is not None
    assert str(job.document_id) == response.json()["id"]
    assert job.job_type == JobType.DOCUMENT_PROCESSING
    assert job.status == JobStatus.PENDING
    assert response.json()["job_status"] == JobStatus.PENDING
