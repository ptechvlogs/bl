from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DocumentBase(BaseModel):
    original_filename: str
    stored_filename: str
    file_path: str
    mime_type: str
    size_bytes: int
    status: str

    class Config:
        from_attributes = True


class DocumentRead(DocumentBase):
    id: int
    page_count: Optional[int] | None = None
    content_text: Optional[str] | None = None
    error_message: Optional[str] | None = None
    created_at: datetime
    updated_at: datetime


class DocumentListItem(BaseModel):
    id: int
    original_filename: str
    stored_filename: str
    size_bytes: int
    page_count: Optional[int] | None = None
    status: str

    class Config:
        from_attributes = True