import pytest
from app.services.pdf_processing import chunk_page_text


def test_chunking_returns_chunks():
    text = " ".join(f"word{i}" for i in range(2100))
    chunks = chunk_page_text(text, chunk_size=900, overlap=150)
    assert len(chunks) == 3
    assert chunks[0].split()[-1] == chunks[1].split()[149]


def test_empty_text_returns_empty_list():
    assert chunk_page_text("   ") == []


def test_invalid_overlap_raises():
    with pytest.raises(ValueError):
        chunk_page_text("some text", chunk_size=10, overlap=10)
