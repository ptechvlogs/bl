## PDF Upload Agent (FastAPI)

### Overview
Upload a PDF via API; a background agent extracts text and page count, and stores the record in SQLite.

### Quick start
1. Install deps
```bash
pip install -r /workspace/requirements.txt
```
2. Run server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
3. Upload a PDF
```bash
curl -F "file=@/path/to/file.pdf" http://localhost:8000/upload
```

### Endpoints
- POST `/upload`: Upload a PDF
- GET `/documents`: List documents
- GET `/documents/{id}`: Get a document
- GET `/healthz`: Health check

### Config
- SQLite at `/workspace/data.db` by default. Override with env `DATABASE_URL` (e.g. `sqlite:////workspace/custom.db`).
- Files stored at `/workspace/storage`.