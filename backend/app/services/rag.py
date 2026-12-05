from openai import OpenAI
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models import DocumentChunk
from app.services.embeddings import embed_texts


def retrieve_chunks(db: Session, owner_id: int, question: str, top_k: int = 5):
    query_vector = embed_texts([question])[0]
    distance = DocumentChunk.embedding.cosine_distance(query_vector)
    statement = (
        select(DocumentChunk)
        .where(DocumentChunk.owner_id == owner_id)
        .order_by(distance)
        .limit(top_k)
    )
    return list(db.scalars(statement).all())


def generate_answer(question: str, chunks: list[DocumentChunk]) -> str:
    if not chunks:
        return "I couldn't find relevant information in your uploaded documents. Try uploading a document or rephrasing your question."
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to your .env file.")
    context = "\n\n".join(
        f"[Source {i + 1}: document_id={chunk.document_id}, page={chunk.page_number}]\n{chunk.content}"
        for i, chunk in enumerate(chunks)
    )
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.openai_model,
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are AI-Powered Developer Knowledge Assistant, a technical-document assistant. Answer using only the supplied "
                    "document context. Do not invent facts or citations. If the context is insufficient, "
                    "say so clearly. Cite supporting sources as [Source 1], [Source 2], etc."
                ),
            },
            {
                "role": "user",
                "content": f"DOCUMENT CONTEXT:\n{context}\n\nQUESTION:\n{question}",
            },
        ],
    )
    return response.choices[0].message.content or "I couldn't generate an answer."
