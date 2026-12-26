from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    status
)

from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.schemas.processing import ProcessingResponse
from app.services.processing_service import process_document

from app.db.session import get_db
from app.schemas.document import DocumentResponse

from app.services import document_service, user_service


router = APIRouter()


@router.post("/import")
async def import_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    user = user_service.get_local_user(db)

    try:

        content = await file.read()

        document, created = document_service.import_document(
            db=db,
            user_id=user.id,
            filename=file.filename or "",
            content=content
        )

        response_data = DocumentResponse.model_validate(
            document
        ).model_dump(mode="json")

        response_data["already_imported"] = not created

        return JSONResponse(
            content=response_data,
            status_code=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            )
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        await file.close()

@router.post(
    "/{document_id}/process",
    response_model=ProcessingResponse
)
def process_document_endpoint(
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

    try:

        result = process_document(
            db=db,
            document=document
        )

        return {
            **result,
            "status": "completed"
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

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