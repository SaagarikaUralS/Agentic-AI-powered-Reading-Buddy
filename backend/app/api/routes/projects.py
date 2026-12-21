from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services import project_service, user_service
from app.services.document_service import get_document


router = APIRouter()


@router.post("/", response_model=ProjectResponse, status_code=201)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    try:
        return project_service.create_project(
            db=db,
            user_id=user.id,
            name=project_data.name,
            description=project_data.description
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create project."
        )


@router.get("/", response_model=list[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    return project_service.get_projects(
        db=db,
        user_id=user.id
    )


@router.get("/{project_id}", response_model=ProjectResponse)
def retrieve_project(
    project_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    project = project_service.get_project(
        db=db,
        project_id=project_id,
        user_id=user.id
    )

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return project


@router.post("/{project_id}/documents/{document_id}")
def add_document(
    project_id: int,
    document_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    project = project_service.get_project(
        db=db,
        project_id=project_id,
        user_id=user.id
    )

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    document = get_document(
        db=db,
        document_id=document_id,
        user_id=user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    project_service.add_document_to_project(
        db=db,
        project=project,
        document=document
    )

    return {"message": "Document added to project successfully."}


@router.delete("/{project_id}/documents/{document_id}")
def remove_document(
    project_id: int,
    document_id: int,
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    project = project_service.get_project(
        db=db,
        project_id=project_id,
        user_id=user.id
    )

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    document = get_document(
        db=db,
        document_id=document_id,
        user_id=user.id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    project_service.remove_document_from_project(
        db=db,
        project=project,
        document=document
    )

    return {"message": "Document removed from project successfully."}