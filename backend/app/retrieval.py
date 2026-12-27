import re
from collections import defaultdict
from rank_bm25 import BM25Okapi
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer, CrossEncoder
from .config import settings

def tokenize(text): return re.findall(r"[a-zA-Z0-9_+#.-]+", text.lower())

class RetrievalEngine:
    def __init__(self):
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key or None)
        self.embedder = SentenceTransformer(settings.embedding_model)
        self.reranker = CrossEncoder(settings.reranker_model)
        self.collection = settings.qdrant_collection
        names = [c.name for c in self.client.get_collections().collections]
        if self.collection not in names:
            self.client.create_collection(collection_name=self.collection,
                vectors_config=models.VectorParams(size=self.embedder.get_sentence_embedding_dimension(),
                                                   distance=models.Distance.COSINE))

    def index(self, document_id, filename, chunks):
        vectors = self.embedder.encode([c["text"] for c in chunks], normalize_embeddings=True).tolist()
        points = [models.PointStruct(id=c["id"], vector=v, payload={
            "document_id": document_id, "filename": filename, "page": c["page"], "text": c["text"]})
            for c, v in zip(chunks, vectors)]
        if points: self.client.upsert(collection_name=self.collection, points=points, wait=True)

    def delete_document(self, document_id):
        self.client.delete(collection_name=self.collection, points_selector=models.FilterSelector(
            filter=models.Filter(must=[models.FieldCondition(key="document_id",
                match=models.MatchValue(value=document_id))])))

    def search(self, query, top_k=8, document_ids=None, lexical_only=False):
        filt = models.Filter(must=[models.FieldCondition(key="document_id",
            match=models.MatchAny(any=document_ids))]) if document_ids else None
        dense = []
        if not lexical_only:
            vector = self.embedder.encode(query, normalize_embeddings=True).tolist()
            dense = self.client.query_points(collection_name=self.collection, query=vector,
                query_filter=filt, limit=max(top_k*5, 30), with_payload=True).points
        records, _ = self.client.scroll(collection_name=self.collection, scroll_filter=filt,
            limit=10000, with_payload=True, with_vectors=False)
        corpus = [p for p in records if p.payload and p.payload.get("text")]
        lexical = []
        if corpus:
            bm25 = BM25Okapi([tokenize(p.payload["text"]) for p in corpus])
            scores = bm25.get_scores(tokenize(query))
            lexical = sorted(zip(corpus, scores), key=lambda x:x[1], reverse=True)[:max(top_k*5,30)]
        fused, payloads = defaultdict(float), {}
        for rank, hit in enumerate(dense, 1):
            fused[str(hit.id)] += 1/(60+rank); payloads[str(hit.id)] = hit.payload
        for rank, (hit, _) in enumerate(lexical, 1):
            fused[str(hit.id)] += 1/(60+rank); payloads[str(hit.id)] = hit.payload
        ids = sorted(fused, key=fused.get, reverse=True)[:max(top_k*3,top_k)]
        candidates = [{"id": pid, **payloads[pid], "rrf_score": fused[pid]} for pid in ids]
        if not candidates: return []
        scores = self.reranker.predict([(query,c["text"]) for c in candidates]).tolist()
        for c,s in zip(candidates,scores): c["rerank_score"] = float(s)
        return sorted(candidates,key=lambda x:x["rerank_score"],reverse=True)[:top_k]
