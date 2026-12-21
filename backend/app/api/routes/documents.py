from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.document import DocumentResponse
from app.services import document_service, user_service


router = APIRouter()


@router.get("/", response_model=list[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    return document_service.get_documents(
        db=db,
        user_id=user.id
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def retrieve_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    document = document_service.get_document(
        db=db,
        document_id=document_id,
        user_id=user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document