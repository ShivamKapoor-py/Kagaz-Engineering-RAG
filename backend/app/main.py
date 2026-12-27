import uuid, time
from pathlib import Path
from fastapi import FastAPI, Depends, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db, Document
from .ingest import extract_pages, chunk_pages
from .retrieval import RetrievalEngine
from .generation import generate_answer

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Kagaz API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
_engine = None

def retrieval():
    global _engine
    if _engine is None:
        try: _engine = RetrievalEngine()
        except Exception as exc: raise HTTPException(503, f"Retrieval service unavailable: {exc}")
    return _engine

@app.get("/health")
def health(): return {"status":"ok","service":"kagaz-api","version":"1.0.0"}

@app.get("/api/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [{"id":d.id,"filename":d.filename,"file_type":d.file_type,"status":d.status,
        "chunk_count":d.chunk_count,"created_at":d.created_at.isoformat(),
        "content_preview":d.content_preview} for d in docs]

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = Path(file.filename or "upload").name
    raw = await file.read()
    if len(raw) > settings.max_upload_mb*1024*1024: raise HTTPException(413,"File too large")
    try:
        chunks = chunk_pages(extract_pages(filename, raw))
        if not chunks: raise ValueError("No extractable text found")
        doc_id = str(uuid.uuid4())
        retrieval().index(doc_id, filename, chunks)
    except Exception as exc: raise HTTPException(400, str(exc))
    doc = Document(id=doc_id,filename=filename,file_type=Path(filename).suffix.lower(),
        status="indexed",chunk_count=len(chunks),content_preview=" ".join(c["text"] for c in chunks)[:400])
    db.add(doc); db.commit(); db.refresh(doc)
    return {"id":doc.id,"filename":doc.filename,"file_type":doc.file_type,"status":doc.status,
        "chunk_count":doc.chunk_count,"created_at":doc.created_at.isoformat(),"content_preview":doc.content_preview}

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: str, db: Session = Depends(get_db)):
    doc=db.get(Document,document_id)
    if not doc: raise HTTPException(404,"Document not found")
    try: retrieval().delete_document(document_id)
    except Exception as exc: raise HTTPException(503,str(exc))
    db.delete(doc); db.commit()
    return {"deleted":document_id}

@app.post("/api/ask")
def ask(payload: dict):
    question = str(payload.get("question","")).strip()
    if len(question)<3 or len(question)>2000: raise HTTPException(422,"Question must be 3–2000 characters")
    started=time.perf_counter()
    results=retrieval().search(question,top_k=min(max(int(payload.get("top_k",5)),1),10),
        document_ids=payload.get("document_ids"))
    selected=results[:settings.final_k]
    for i,p in enumerate(selected,1): p["citation_id"]=f"C{i}"
    answer,grounded=generate_answer(question,selected)
    citations=[{"citation_id":p["citation_id"],"document_id":p["document_id"],
        "filename":p["filename"],"page":p.get("page"),"text":p["text"],
        "score":float(p.get("rerank_score",0))} for p in selected]
    return {"answer":answer,"citations":citations,"grounded":grounded,
        "retrieval":{"candidate_count":len(results),"reranked_count":len(selected),
        "latency_ms":round((time.perf_counter()-started)*1000,2)}}
