import fitz
from dataclasses import dataclass


@dataclass
class PageText:
    page_number: int
    text: str


def extract_pages(file_path: str) -> list[PageText]:
    pages: list[PageText] = []
    with fitz.open(file_path) as pdf:
        for index, page in enumerate(pdf):
            text = page.get_text("text").strip()
            if text:
                pages.append(PageText(page_number=index + 1, text=" ".join(text.split())))
    return pages


def chunk_page_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0")
    words = text.split()
    if not words:
        return []
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        chunk = " ".join(words[start:start + chunk_size])
        if chunk:
            chunks.append(chunk)
        if start + chunk_size >= len(words):
            break
    return chunks
