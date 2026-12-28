
import time
import uuid
from pathlib import Path

from fastapi import (
    FastAPI,
    Depends,
    File,
    UploadFile,
    HTTPException,
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .config import settings
from .db import Base, engine, get_db, Document
from .ingest import extract_pages, chunk_pages
from .retrieval import RetrievalEngine
from .generation import generate_answer


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Kagaz API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_engine = None


def retrieval():
    global _engine

    if _engine is None:
        _engine = RetrievalEngine()

    return _engine


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "kagaz-api",
        "version": "1.0.0",
    }


@app.get("/api/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = (
        db.query(Document)
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "status": doc.status,
            "chunk_count": doc.chunk_count,
            "created_at": doc.created_at.isoformat(),
            "content_preview": doc.content_preview,
        }
        for doc in docs
    ]


@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    filename = Path(file.filename or "upload").name
    raw = await file.read()

    if len(raw) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "File too large")

    try:
        pages = extract_pages(filename, raw)
        chunks = chunk_pages(pages)

        if not chunks:
            raise ValueError("No extractable text found")

        doc_id = str(uuid.uuid4())

        doc = Document(
            id=doc_id,
            filename=filename,
            file_type=Path(filename).suffix.lower(),
            status="processing",
            chunk_count=len(chunks),
            content_preview=" ".join(
                chunk["text"] for chunk in chunks
            )[:400],
        )

        db.add(doc)
        db.commit()

        try:
            retrieval().index(doc_id, filename, chunks)

            doc.status = "indexed"
            db.commit()

        except Exception:
            db.rollback()
            db.delete(doc)
            db.commit()
            raise

        return {
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "status": doc.status,
            "chunk_count": doc.chunk_count,
            "created_at": doc.created_at.isoformat(),
            "content_preview": doc.content_preview,
        }

    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Document upload failed. Check backend logs."
        )


@app.delete("/api/documents/{document_id}")
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
):
    doc = db.get(Document, document_id)

    if not doc:
        raise HTTPException(404, "Document not found")

    try:
        retrieval().delete_document(document_id)
        db.delete(doc)
        db.commit()

        return {"deleted": document_id}

    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Document deletion failed. Check backend logs."
        )


@app.post("/api/ask")
def ask(payload: dict):
    question = str(payload.get("question", "")).strip()

    if len(question) < 3 or len(question) > 2000:
        raise HTTPException(
            422,
            "Question must be 3–2000 characters",
        )

    started = time.perf_counter()

    try:
        results = retrieval().search(
            question,
            top_k=min(
                max(int(payload.get("top_k", 5)), 1),
                10,
            ),
            document_ids=payload.get("document_ids"),
        )

        selected = results[:settings.final_k]

        for i, passage in enumerate(selected, 1):
            passage["citation_id"] = f"C{i}"

        answer, grounded = generate_answer(question, selected)

        citations = [
            {
                "citation_id": passage["citation_id"],
                "document_id": passage["document_id"],
                "filename": passage["filename"],
                "page": passage.get("page"),
                "text": passage["text"],
                "score": float(
                    passage.get("rerank_score", 0)
                ),
            }
            for passage in selected
        ]

        return {
            "answer": answer,
            "citations": citations,
            "grounded": grounded,
            "retrieval": {
                "candidate_count": len(results),
                "reranked_count": len(selected),
                "latency_ms": round(
                    (time.perf_counter() - started) * 1000,
                    2,
                ),
            },
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            500,
            "Question processing failed. Check backend logs."
        )
