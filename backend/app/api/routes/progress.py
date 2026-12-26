from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.user_service import get_local_user
from app.services.document_service import get_document
from app.services.progress_service import (
    get_reading_progress,
    update_reading_progress,
)
from app.schemas.progress import (
    ReadingProgressUpdate,
    ReadingProgressResponse,
)

router = APIRouter()


@router.get(
    "/documents/{document_id}/progress",
    response_model=ReadingProgressResponse,
)
def retrieve_progress(
    document_id: int,
    db: Session = Depends(get_db),
):
    user = get_local_user(db)

    document = get_document(db, document_id, user.id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    progress = get_reading_progress(db, user.id, document_id)

    if not progress:
        raise HTTPException(
            status_code=404,
            detail="Reading progress not found.",
        )

    return progress


@router.put(
    "/documents/{document_id}/progress",
    response_model=ReadingProgressResponse,
)
def save_progress(
    document_id: int,
    progress_data: ReadingProgressUpdate,
    db: Session = Depends(get_db),
):
    user = get_local_user(db)

    document = get_document(db, document_id, user.id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    try:
        progress = update_reading_progress(
            db=db,
            user_id=user.id,
            document_id=document_id,
            progress_data=progress_data,
        )

        return progress

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )