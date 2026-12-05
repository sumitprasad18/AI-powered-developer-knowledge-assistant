from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User, Document
from app.schemas import AskRequest, AskResponse, SourceResponse
from app.security import get_current_user
from app.services.rag import retrieve_chunks, generate_answer

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chunks = retrieve_chunks(db, user.id, payload.question, payload.top_k)
    try:
        answer = generate_answer(payload.question, chunks)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    sources = []
    seen = set()
    for chunk in chunks:
        key = (chunk.document_id, chunk.page_number)
        if key in seen:
            continue
        seen.add(key)
        doc = db.query(Document).filter(Document.id == chunk.document_id, Document.owner_id == user.id).first()
        if doc:
            sources.append(SourceResponse(
                document_id=doc.id, filename=doc.filename,
                page_number=chunk.page_number, excerpt=chunk.content[:280]
            ))
    return AskResponse(answer=answer, sources=sources)
