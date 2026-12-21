from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    title: str
    author: str | None
    file_format: str
    language: str | None
    total_pages: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)