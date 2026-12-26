from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.reading import (
    PassageResponse,
    ChapterResponse,
    PassageListResponse,
    ChapterListResponse
)

from app.services import (
    user_service,
    document_service,
    reading_service
)


router = APIRouter()


@router.get(
    "/documents/{document_id}/chapters",
    response_model=ChapterListResponse
)
def list_chapters(
    document_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    document = document_service.get_document(
        db,
        document_id,
        user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    chapters = reading_service.get_document_chapters(
        db,
        document_id
    )

    return {
        "document_id": document_id,
        "total": len(chapters),
        "chapters": [
            {
                "id": chapter.id,
                "document_id": chapter.document_id,
                "title": chapter.title,
                "chapter_index": chapter.chapter_index,
                "source_ref": chapter.source_ref,
                "start_location": chapter.start_location,
                "end_location": chapter.end_location,
                "passage_count": len(chapter.passages)
            }
            for chapter in chapters
        ]
    }


@router.get(
    "/documents/{document_id}/chapters/{chapter_id}",
    response_model=ChapterResponse
)
def retrieve_chapter(
    document_id: int,
    chapter_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    document = document_service.get_document(
        db,
        document_id,
        user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    chapter = reading_service.get_chapter(
        db,
        document_id,
        chapter_id
    )

    if not chapter:
        raise HTTPException(
            status_code=404,
            detail="Chapter not found."
        )

    return {
        "id": chapter.id,
        "document_id": chapter.document_id,
        "title": chapter.title,
        "chapter_index": chapter.chapter_index,
        "source_ref": chapter.source_ref,
        "start_location": chapter.start_location,
        "end_location": chapter.end_location,
        "passage_count": len(chapter.passages)
    }


@router.get(
    "/documents/{document_id}/passages",
    response_model=PassageListResponse
)
def list_passages(
    document_id: int,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    chapter_id: int | None = Query(default=None),
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    document = document_service.get_document(
        db,
        document_id,
        user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if chapter_id is not None:

        chapter = reading_service.get_chapter(
            db,
            document_id,
            chapter_id
        )

        if not chapter:
            raise HTTPException(
                status_code=404,
                detail="Chapter not found."
            )

    result = reading_service.get_document_passages(
        db=db,
        document_id=document_id,
        offset=offset,
        limit=limit,
        chapter_id=chapter_id
    )

    return {
        "document_id": document_id,
        "total": result["total"],
        "offset": offset,
        "limit": limit,
        "passages": result["passages"]
    }


@router.get(
    "/passages/{passage_id}",
    response_model=PassageResponse
)
def retrieve_passage(
    passage_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    passage = reading_service.get_passage(
        db,
        passage_id
    )

    if not passage:
        raise HTTPException(
            status_code=404,
            detail="Passage not found."
        )

    # Verify that the passage belongs to the local user's document.
    chapter = passage.chapter

    document = document_service.get_document(
        db,
        chapter.document_id,
        user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Passage not found."
        )

    return passage