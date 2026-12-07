# learning-rags

FastAPI service for document retrieval (RAG). Managed with [uv](https://docs.astral.sh/uv/).

## Setup

```bash
uv sync                      # creates .venv and installs dependencies
cp .env.example .env         # then set JWT_SECRET (openssl rand -hex 32)
docker compose up -d postgres
uv run alembic upgrade head
```

## Run

```bash
uv run uvicorn app.main:app --reload
```

Health check: http://127.0.0.1:8000/health — API docs: http://127.0.0.1:8000/docs

## Upload a document

`POST /documents` (multipart form, `Authorization: Bearer <jwt>`).

| Field | Notes |
|---|---|
| `file` | pdf, doc, docx, txt, csv, xls or xlsx; up to `MAX_UPLOAD_SIZE_BYTES` |
| `source` | where the document came from, e.g. `manual` |
| `name` | display name |

The organization and profile are read from the token's `organization_id` and `profile_id` claims and are never accepted from the request body. The token also needs `sub` and `exp`, and is verified with `JWT_SECRET` (HS256).

```bash
TOKEN=$(uv run python -m scripts.create_dev_token --org acme --profile pi)
curl -H "Authorization: Bearer $TOKEN" \
  -F file=@report.pdf -F source=manual -F name="Report" \
  http://127.0.0.1:8000/documents
```

## Migrations

```bash
uv run alembic revision --autogenerate -m "describe the change"
uv run alembic upgrade head
```

## Test and lint

```bash
uv run pytest                                   # DB tests are skipped without TEST_DATABASE_URL
TEST_DATABASE_URL=postgresql+psycopg://rag:rag@localhost:5432/rag_test uv run pytest
uv run ruff check . && uv run ruff format --check .
```

`TEST_DATABASE_URL` must point at a dedicated database: the tests drop and recreate its tables.
