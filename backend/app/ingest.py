import io, re, uuid
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument

SUPPORTED = {".pdf", ".docx", ".txt", ".md"}

def extract_pages(filename: str, raw: bytes):
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED: raise ValueError(f"Unsupported file type: {ext}")
    if ext == ".pdf":
        return [{"page": i + 1, "text": p.extract_text() or ""} for i, p in enumerate(PdfReader(io.BytesIO(raw)).pages)]
    if ext == ".docx":
        doc = DocxDocument(io.BytesIO(raw))
        return [{"page": 1, "text": "\n".join(p.text for p in doc.paragraphs if p.text.strip())}]
    return [{"page": 1, "text": raw.decode("utf-8", errors="replace")}]

def chunk_pages(pages, chunk_size=900, overlap=140):
    chunks = []
    for page in pages:
        text = re.sub(r"\s+", " ", page["text"]).strip()
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            segment = text[start:end].strip()
            if segment: chunks.append({"id": str(uuid.uuid4()), "page": page["page"], "text": segment})
            if end >= len(text): break
            start = max(end - overlap, start + 1)
    return chunks
