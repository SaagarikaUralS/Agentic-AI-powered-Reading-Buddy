from sqlalchemy.orm import Session

from app.models.document import Document


def get_documents(db: Session, user_id: int):

    return db.query(Document).filter(
        Document.user_id == user_id
    ).order_by(Document.created_at.desc()).all()


def get_document(
    db: Session,
    document_id: int,
    user_id: int
):

    return db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()