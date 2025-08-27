import os
import uuid
from typing import List

from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from .database import Base, engine, get_db, SessionLocal
from .models import Document
from .schemas import DocumentRead, DocumentListItem
from .agent import process_pdf_background

# Ensure storage directory exists
STORAGE_DIR = os.getenv("STORAGE_DIR", "/workspace/storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

# Create tables if not exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="PDF Upload Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static UI assets
STATIC_DIR = "/workspace/static"
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
async def index():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="UI not found")
    return FileResponse(index_path, media_type="text/html")


@app.get("/files/{stored_filename}")
async def serve_file(stored_filename: str):
    # prevent path traversal
    if "/" in stored_filename or ".." in stored_filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    abs_path = os.path.join(STORAGE_DIR, stored_filename)
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(abs_path, media_type="application/pdf")


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/upload", response_model=DocumentRead)
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if file.content_type not in ("application/pdf", "application/x-pdf", "binary/octet-stream"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Generate a unique stored filename
    file_ext = ".pdf"
    stored_filename = f"{uuid.uuid4().hex}{file_ext}"
    abs_path = os.path.join(STORAGE_DIR, stored_filename)

    # Persist to disk
    contents = await file.read()
    try:
        with open(abs_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to store file: {e}")

    # Create DB row with pending status
    doc = Document(
        original_filename=file.filename or stored_filename,
        stored_filename=stored_filename,
        file_path=abs_path,
        mime_type=file.content_type or "application/pdf",
        size_bytes=len(contents),
        status="pending",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Kick off background processing
    background_tasks.add_task(process_pdf_background, doc.id, SessionLocal)

    return doc


@app.get("/documents", response_model=List[DocumentListItem])
def list_documents(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    q = db.query(Document).order_by(Document.created_at.desc()).offset(skip).limit(limit)
    rows = q.all()
    return rows


@app.get("/documents/{document_id}", response_model=DocumentRead)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc