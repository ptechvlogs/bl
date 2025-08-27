from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Integer, String, Text, DateTime

from .database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String(512), nullable=False, index=True)
    stored_filename = Column(String(512), nullable=False, unique=True)
    file_path = Column(String(1024), nullable=False, unique=True)
    mime_type = Column(String(128), nullable=False, default="application/pdf")
    size_bytes = Column(Integer, nullable=False, default=0)

    page_count = Column(Integer, nullable=True)
    content_text = Column(Text, nullable=True)

    status = Column(String(32), nullable=False, default="pending")  # pending | processed | failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)