from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PassageResponse(BaseModel):
    id: int
    stable_id: str
    chapter_id: int
    passage_index: int
    content: str
    page_number: int | None
    epub_location: str | None
    location_data: dict | None

    model_config = ConfigDict(from_attributes=True)


class ChapterResponse(BaseModel):
    id: int
    document_id: int
    title: str
    chapter_index: int
    source_ref: str | None
    start_location: str | None
    end_location: str | None
    passage_count: int

    model_config = ConfigDict(from_attributes=True)


class PassageListResponse(BaseModel):
    document_id: int
    total: int
    offset: int
    limit: int
    passages: list[PassageResponse]


class ChapterListResponse(BaseModel):
    document_id: int
    total: int
    chapters: list[ChapterResponse]