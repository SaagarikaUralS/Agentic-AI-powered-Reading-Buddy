from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.reading_progress import ReadingProgress
from app.models.chapter import Chapter
from app.models.passage import Passage


def get_reading_progress(db: Session, user_id: int, document_id: int):
    return (
        db.query(ReadingProgress)
        .filter(
            ReadingProgress.user_id == user_id,
            ReadingProgress.document_id == document_id,
        )
        .first()
    )


def update_reading_progress(
    db: Session,
    user_id: int,
    document_id: int,
    progress_data,
):
    progress = get_reading_progress(db, user_id, document_id)

    # Validate chapter reference
    if progress_data.chapter_id is not None:
        chapter = db.query(Chapter).filter(
            Chapter.id == progress_data.chapter_id,
            Chapter.document_id == document_id,
        ).first()

        if not chapter:
            raise ValueError("Chapter does not belong to this document.")

    # Validate passage reference
    if progress_data.passage_id is not None:
        passage = (
            db.query(Passage)
            .join(Chapter)
            .filter(
                Passage.id == progress_data.passage_id,
                Chapter.document_id == document_id,
            )
            .first()
        )

        if not passage:
            raise ValueError("Passage does not belong to this document.")

        if (
            progress_data.chapter_id is not None
            and passage.chapter_id != progress_data.chapter_id
        ):
            raise ValueError("Passage does not belong to the specified chapter.")

    if progress is None:
        progress = ReadingProgress(
            user_id=user_id,
            document_id=document_id,
        )
        db.add(progress)

    progress.chapter_id = progress_data.chapter_id
    progress.passage_id = progress_data.passage_id
    progress.page_number = progress_data.page_number
    progress.epub_cfi = progress_data.epub_cfi
    progress.progress_percentage = progress_data.progress_percentage
    progress.last_read_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(progress)

    return progress