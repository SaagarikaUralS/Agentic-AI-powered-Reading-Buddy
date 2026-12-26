from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReadingProgressUpdate(BaseModel):
    chapter_id: int | None = None
    passage_id: int | None = None
    page_number: int | None = Field(default=None, ge=1)
    epub_cfi: str | None = None
    progress_percentage: float = Field(ge=0, le=100)


class ReadingProgressResponse(BaseModel):
    id: int
    user_id: int
    document_id: int
    chapter_id: int | None
    passage_id: int | None
    page_number: int | None
    epub_cfi: str | None
    progress_percentage: float
    last_read_at: datetime

    model_config = ConfigDict(from_attributes=True)