from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db import get_db
from app.models import User, Document, DocumentChunk
from app.schemas import DocumentResponse
from app.security import get_current_user
from app.services.pdf_processing import extract_pages, chunk_page_text
from app.services.embeddings import embed_texts

router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.get("", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    docs = db.query(Document).filter(Document.owner_id == user.id).order_by(Document.created_at.desc()).all()
    return [
        DocumentResponse(id=d.id, filename=d.filename, page_count=d.page_count,
                         status=d.status, created_at=d.created_at.isoformat())
        for d in docs
    ]


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if file.content_type != "application/pdf" and not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if not content or len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"PDF must be between 1 byte and {settings.max_upload_mb} MB")
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename or "document.pdf").name
    stored_path = upload_dir / f"{uuid4().hex}.pdf"
    stored_path.write_bytes(content)

    try:
        pages = extract_pages(str(stored_path))
        if not pages:
            raise ValueError("No extractable text found. Scanned PDFs requiring OCR are not supported yet.")
        prepared = []
        for page in pages:
            for index, chunk in enumerate(chunk_page_text(page.text)):
                prepared.append((page.page_number, index, chunk))
        vectors = embed_texts([item[2] for item in prepared])
        document = Document(owner_id=user.id, filename=safe_name, stored_path=str(stored_path),
                            page_count=len(pages), status="processed")
        db.add(document)
        db.flush()
        for (page_number, chunk_index, content_text), vector in zip(prepared, vectors):
            db.add(DocumentChunk(document_id=document.id, owner_id=user.id,
                                 page_number=page_number, chunk_index=chunk_index,
                                 content=content_text, embedding=vector))
        db.commit()
        db.refresh(document)
        return DocumentResponse(id=document.id, filename=document.filename,
                                page_count=document.page_count, status=document.status,
                                created_at=document.created_at.isoformat())
    except Exception as exc:
        db.rollback()
        stored_path.unlink(missing_ok=True)
        if isinstance(exc, ValueError):
            raise HTTPException(status_code=422, detail=str(exc))
        raise HTTPException(status_code=500, detail=f"Document processing failed: {exc}") from exc


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.query(Document).filter(Document.id == document_id, Document.owner_id == user.id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    Path(document.stored_path).unlink(missing_ok=True)
    db.delete(document)
    db.commit()
    return None
