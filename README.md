# AI-Powered Developer Knowledge Assistant

AI-Powered Developer Knowledge Assistant is a developer knowledge assistant that lets a user upload technical PDFs and ask questions grounded in those documents. It uses Retrieval-Augmented Generation (RAG): extract document text, split it into chunks, embed those chunks, retrieve relevant passages, and ask an LLM to answer using the retrieved evidence.

> **Project status:** Working MVP foundation. This is an initial implementation, not a claim of production readiness.

## Features in this MVP

- User registration and login using JWT
- PDF upload with file validation
- Page-aware text extraction with PyMuPDF
- Overlapping text chunking
- Sentence Transformers embeddings
- PostgreSQL + pgvector similarity search
- RAG question answering through the OpenAI API
- Source citations containing document name and page number
- React interface for login, upload, document listing and chat
- Docker Compose development environment
- Backend tests and API documentation

## Architecture

```text
React (5173)
   |
   | HTTP + Bearer JWT
   v
FastAPI (8000)
   |-- Auth service (password hashing + JWT)
   |-- Document service (PDF validation + PyMuPDF)
   |-- Chunker (page-aware overlapping chunks)
   |-- Embedding service (Sentence Transformers)
   |-- Retrieval service (pgvector cosine distance)
   |-- RAG service (OpenAI chat completion)
   |
   v
PostgreSQL + pgvector
   |-- users
   |-- documents
   |-- document_chunks (text, page, embedding)
```

## Quick start with Docker

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Change `POSTGRES_PASSWORD`, `DATABASE_URL`, and `JWT_SECRET_KEY` consistently. Add your OpenAI API key to `OPENAI_API_KEY`.
4. Run:

```bash
docker compose up --build
```

5. Open:
   - Frontend: http://localhost:5173
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

The first startup downloads the embedding model and may take a few minutes.

## Local backend development (without Docker)

Use Python 3.11 or 3.12 recommended.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Make sure PostgreSQL with the pgvector extension is running and `DATABASE_URL` in the root `.env` points to it. From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

## Environment variables

See `.env.example`. Never commit `.env`, API keys, database passwords or JWT secrets.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Obtain JWT |
| GET | `/api/documents` | List current user's documents |
| POST | `/api/documents/upload` | Upload and index a PDF |
| DELETE | `/api/documents/{document_id}` | Delete a document and its chunks |
| POST | `/api/chat/ask` | Ask a question against indexed documents |

Interactive OpenAPI documentation is available at `/docs`.

## Run tests

From `backend/` with dependencies installed and a test database configured:

```bash
pytest
```

## Current limitations / next engineering milestones

- The first MVP uses synchronous embedding and indexing. Large PDFs should later move to a background job queue.
- Embedding model is configured through `EMBEDDING_MODEL`; changing models requires re-indexing existing documents and matching the vector dimension.
- Retrieval currently searches only the authenticated user's documents, not a selected collection.
- The MVP uses a basic top-k cosine retrieval strategy. Reranking, hybrid search and evaluation datasets are future milestones.
- Add database migrations (Alembic), rate limiting, antivirus scanning, object storage, observability, CI/CD and deployment hardening before production.
- Scanned/image-only PDFs need OCR, which is not included in this first version.
- OpenAI API access and billing are separate from this repository.

## Development

Keep changes small and tested. Suggested branch naming: `feature/pdf-ingestion`, `feature/rag-retrieval`. Use conventional commits such as `feat: add PDF upload`.
