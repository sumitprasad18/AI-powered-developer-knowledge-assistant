# Architecture

AI-Powered Developer Knowledge Assistant begins as a modular monolith. This keeps deployment and debugging manageable while maintaining clear service boundaries.

## Ingestion
1. Authenticated user uploads a PDF.
2. API validates extension, content size and non-empty payload.
3. PyMuPDF extracts text page by page.
4. Text is normalized and divided into overlapping chunks.
5. Sentence Transformers converts each chunk into a 384-dimensional vector.
6. Document metadata, chunks, page numbers and vectors are stored in PostgreSQL/pgvector.

## Query
1. API authenticates the user.
2. Question is embedded using the same embedding model.
3. pgvector cosine distance retrieves the top-k chunks belonging to that user.
4. Retrieved chunks are included as context in an LLM request.
5. The LLM is instructed to answer only from context and cite source labels.
6. API returns answer text and source metadata.

## Data isolation
Every document and chunk stores `owner_id`. Retrieval filters by the authenticated user's ID. Document deletion checks ownership before deleting.

## Important design constraint
The embedding model dimension in the model (`Vector(384)`) must match the selected model. If the model changes, re-index documents and update the schema dimension.
