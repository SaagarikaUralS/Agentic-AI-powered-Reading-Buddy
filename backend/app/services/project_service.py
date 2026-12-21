from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.document import Document


def create_project(
    db: Session,
    user_id: int,
    name: str,
    description: str | None = None
) -> Project:

    project = Project(
        user_id=user_id,
        name=name,
        description=description
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


def get_projects(db: Session, user_id: int):

    return db.query(Project).filter(
        Project.user_id == user_id
    ).order_by(Project.created_at.desc()).all()


def get_project(
    db: Session,
    project_id: int,
    user_id: int
):

    return db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == user_id
    ).first()


def add_document_to_project(
    db: Session,
    project: Project,
    document: Document
):

    if document.user_id != project.user_id:
        raise ValueError("Document does not belong to this user.")

    if document not in project.documents:
        project.documents.append(document)

        db.commit()
        db.refresh(project)

    return project


def remove_document_from_project(
    db: Session,
    project: Project,
    document: Document
):

    if document in project.documents:
        project.documents.remove(document)

        db.commit()
        db.refresh(project)

    return project