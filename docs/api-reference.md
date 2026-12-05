# API Reference

All document and chat endpoints require `Authorization: Bearer <token>`.

## Authentication
- `POST /api/auth/register` — JSON `{ "email": "...", "password": "at least 8 characters" }`
- `POST /api/auth/login` — returns access token
- `GET /api/auth/me` — returns current user

## Documents
- `GET /api/documents` — current user's documents
- `POST /api/documents/upload` — multipart field named `file`
- `DELETE /api/documents/{id}` — delete owned document

## Chat
- `POST /api/chat/ask` — JSON `{ "question": "...", "top_k": 5 }`

See `/docs` on a running API for the interactive OpenAPI schema.
