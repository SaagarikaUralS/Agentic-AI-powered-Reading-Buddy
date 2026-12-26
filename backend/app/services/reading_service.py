from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.chapter import Chapter
from app.models.passage import Passage


def get_document_chapters(
    db: Session,
    document_id: int
):

    return db.query(Chapter).filter(
        Chapter.document_id == document_id
    ).order_by(
        Chapter.chapter_index
    ).all()


def get_chapter(
    db: Session,
    document_id: int,
    chapter_id: int
):

    return db.query(Chapter).filter(
        Chapter.id == chapter_id,
        Chapter.document_id == document_id
    ).first()


def get_document_passages(
    db: Session,
    document_id: int,
    offset: int = 0,
    limit: int = 50,
    chapter_id: int | None = None
):

    query = db.query(Passage).join(
        Chapter,
        Passage.chapter_id == Chapter.id
    ).filter(
        Chapter.document_id == document_id
    )

    if chapter_id is not None:
        query = query.filter(
            Chapter.id == chapter_id
        )

    total = query.count()

    passages = query.order_by(
        Chapter.chapter_index,
        Passage.passage_index
    ).offset(offset).limit(limit).all()

    return {
        "total": total,
        "passages": passages
    }


def get_passage(
    db: Session,
    passage_id: int
):

    return db.query(Passage).filter(
        Passage.id == passage_id
    ).first()