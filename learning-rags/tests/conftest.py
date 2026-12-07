import os
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

TEST_JWT_SECRET = "test-secret-that-is-long-enough-for-hs256"

# app.main builds settings at import time, which requires a JWT secret.
os.environ.setdefault("JWT_SECRET", TEST_JWT_SECRET)

from app.core.config import Settings, get_settings
from app.db.base import Base
from app.db.session import get_session
from app.main import app
from app.models import document, processing_job  # noqa: F401  (registers the model on Base.metadata)


def build_token(
    *,
    organization_id: str | None = "org-1",
    profile_id: str | None = "profile-1",
    user_id: str = "user-1",
    expires_in: timedelta = timedelta(hours=1),
    secret: str = TEST_JWT_SECRET,
) -> str:
    claims: dict[str, object] = {"sub": user_id, "exp": datetime.now(UTC) + expires_in}
    if organization_id is not None:
        claims["organization_id"] = organization_id
    if profile_id is not None:
        claims["profile_id"] = profile_id
    return jwt.encode(claims, secret, algorithm="HS256")


@pytest.fixture
def storage_root(tmp_path: Path) -> Path:
    return tmp_path / "uploads"


@pytest.fixture
def settings(storage_root: Path) -> Settings:
    return Settings(
        jwt_secret=TEST_JWT_SECRET,
        upload_storage_root=storage_root,
        max_upload_size_bytes=1024,
    )


@pytest.fixture(scope="session")
def database_session_factory() -> Iterator[sessionmaker[Session]]:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not set")
    engine = create_engine(database_url)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture
def db_session(database_session_factory: sessionmaker[Session]) -> Iterator[Session]:
    with database_session_factory() as session:
        yield session
        session.rollback()
        session.execute(text("TRUNCATE processing_jobs, documents"))
        session.commit()


@pytest.fixture
def client(settings: Settings, db_session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_session] = lambda: db_session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {build_token()}"}
