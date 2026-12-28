
from collections import defaultdict
import re

from rank_bm25 import BM25Okapi

from .db import SessionLocal, Chunk


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_+#.-]+", text.lower())


class RetrievalEngine:

    def index(self, document_id, filename, chunks):
        """Save document chunks in the database."""

        with SessionLocal() as db:
            records = [
                Chunk(
                    id=chunk["id"],
                    document_id=document_id,
                    page=chunk["page"],
                    text=chunk["text"],
                )
                for chunk in chunks
            ]

            db.add_all(records)
            db.commit()

    def delete_document(self, document_id):
        """Delete all chunks belonging to a document."""

        with SessionLocal() as db:
            db.query(Chunk).filter(
                Chunk.document_id == document_id
            ).delete(synchronize_session=False)

            db.commit()

    def search(
        self,
        query,
        top_k=8,
        document_ids=None,
        lexical_only=False,
    ):
        """Retrieve relevant chunks using BM25."""

        with SessionLocal() as db:
            query_db = db.query(Chunk)

            if document_ids:
                query_db = query_db.filter(
                    Chunk.document_id.in_(document_ids)
                )

            records = query_db.limit(10000).all()

            if not records:
                return []

            tokenized_corpus = [
                tokenize(record.text)
                for record in records
            ]

            bm25 = BM25Okapi(tokenized_corpus)
            scores = bm25.get_scores(tokenize(query))

            ranked = sorted(
                zip(records, scores),
                key=lambda item: item[1],
                reverse=True,
            )

            results = []

            for record, score in ranked[:top_k]:
                results.append({
                    "id": record.id,
                    "document_id": record.document_id,
                    "filename": record.document.filename,
                    "page": record.page,
                    "text": record.text,
                    "rrf_score": float(score),
                    "rerank_score": float(score),
                })

            return results
