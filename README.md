# Kagaz — Engineering Knowledge Intelligence

A full-stack engineering-document RAG starter with BM25 + vector retrieval, Reciprocal Rank Fusion, cross-encoder reranking, grounded answers, citation checks, and CI evaluation.

## Stack
- Frontend: Next.js 14, TypeScript, Tailwind, responsive dark/light UI
- API: FastAPI, SQLAlchemy/SQLite, Qdrant
- Retrieval: BM25 + Sentence Transformers embeddings + Qdrant + RRF + CrossEncoder
- Generation: Google Gemini API via the `google-genai` SDK; model configured through `GEMINI_MODEL`
- Quality: pytest + golden-question evaluation gate + GitHub Actions
- Hosting: Vercel (frontend), Render (API), Qdrant Cloud (vectors)

## Local setup
1. Install Python 3.11+, Node 20+, and Docker.
2. Start Qdrant from repository root: `docker compose up -d`.
3. Backend:
   ```bash
   cd backend
   python -m venv .venv
   # Windows: .venv\\Scripts\\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # Add GEMINI_API_KEY to .env
   uvicorn app.main:app --reload --port 8000
   ```
4. Frontend:
   ```bash
   cd frontend
   npm install
   cp .env.example .env.local
   npm run dev
   ```
5. Open http://localhost:3000, upload engineering docs in Knowledge Library, then ask questions.

API docs: http://localhost:8000/docs

## Environment
Backend `.env`: `GEMINI_API_KEY`, `GEMINI_MODEL` (default `gemini-2.5-flash`), `QDRANT_URL`, `QDRANT_API_KEY`, `QDRANT_COLLECTION`, `EMBEDDING_MODEL`, `RERANKER_MODEL`, `DATABASE_URL`, `CORS_ORIGINS`, `TOP_K`, `FINAL_K`, `MAX_UPLOAD_MB`.
Frontend `.env.local`: `NEXT_PUBLIC_API_URL=http://localhost:8000`.

## Deploy
- Qdrant Cloud: create a cluster and set `QDRANT_URL` + `QDRANT_API_KEY`.
- Render: deploy repository as a Web Service with root `backend`, build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Set API secrets and `CORS_ORIGINS` to your Vercel domain.
- Vercel: import repository, set root directory `frontend`, add `NEXT_PUBLIC_API_URL` pointing to Render.
- GitHub: `git init && git add . && git commit -m "Build Kagaz"`, create an empty GitHub repo, add its remote, and push `main`.

## Evaluation
`cd backend && pip install -r requirements-dev.txt && pytest -q`
`python scripts/evaluate.py --dataset eval/golden_questions.json --threshold 0.60`
The included benchmark is a starter fixture. Replace it with labeled questions and relevant source IDs from your own corpus before claiming production quality.

## Important production hardening
This is a showcase-ready reference implementation, not a finished enterprise security product. Before handling confidential data, add SSO/OIDC, tenant-aware document ACLs, malware scanning, object storage, PostgreSQL migrations, rate limiting, audit logs, backups, observability, and per-tenant retrieval filters. SQLite and local document processing are intended for a single-instance demo.
