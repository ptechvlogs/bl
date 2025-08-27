import os
from typing import Optional

from sqlalchemy.orm import Session
from pypdf import PdfReader

from .models import Document


def process_pdf_background(document_id: int, db_factory) -> None:
    """
    Background task: extract text and page count from the stored PDF.
    db_factory: callable returning a new Session (e.g., SessionLocal)
    """
    db: Optional[Session] = None
    try:
        db = db_factory()
        doc: Document | None = db.query(Document).filter(Document.id == document_id).first()
        if doc is None:
            return

        file_path = doc.file_path
        if not os.path.exists(file_path):
            doc.status = "failed"
            doc.error_message = f"File not found at {file_path}"
            db.commit()
            return

        try:
            reader = PdfReader(file_path)
            doc.page_count = len(reader.pages)

            extracted_chunks: list[str] = []
            for page in reader.pages:
                try:
                    extracted_chunks.append(page.extract_text() or "")
                except Exception:
                    extracted_chunks.append("")

            doc.content_text = "\n\n".join(extracted_chunks).strip()
            doc.status = "processed"
            doc.error_message = None
        except Exception as e:
            doc.status = "failed"
            doc.error_message = str(e)
        finally:
            db.commit()
    finally:
        if db is not None:
            db.close()