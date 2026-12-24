import hashlib
import os

from pathlib import Path

from sqlalchemy.orm import Session

from app.models.document import Document
from app.services.document_processor import (
    validate_file,
    extract_metadata
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

BOOK_STORAGE = PROJECT_ROOT / "data" / "books"

MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB


def calculate_file_hash(content: bytes) -> str:

    return hashlib.sha256(content).hexdigest()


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


def import_document(
    db: Session,
    user_id: int,
    filename: str,
    content: bytes
):

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 100 MB size limit.")

    if not content:
        raise ValueError("Uploaded file is empty.")

    extension = Path(filename).suffix.lower().lstrip(".")

    if extension not in {"pdf", "epub"}:
        raise ValueError("Only PDF and EPUB files are supported.")

    # Calculate SHA-256 hash
    file_hash = calculate_file_hash(content)

    # Check for duplicate imports
    existing_document = db.query(Document).filter(
        Document.user_id == user_id,
        Document.file_hash == file_hash
    ).first()

    if existing_document:
        return existing_document, False

    # Create temporary file for validation and metadata extraction
    user_storage = BOOK_STORAGE / str(user_id)
    user_storage.mkdir(parents=True, exist_ok=True)

    final_path = user_storage / f"{file_hash}.{extension}"
    temp_path = user_storage / f".{file_hash}.tmp.{extension}"

    try:
        temp_path.write_bytes(content)

        validate_file(temp_path, extension)

        metadata = extract_metadata(temp_path, extension)

        # Move validated file into permanent storage
        os.replace(temp_path, final_path)

        document = Document(
            user_id=user_id,
            title=metadata["title"],
            author=metadata["author"],
            file_path=str(final_path.resolve()),
            file_format=extension,
            file_hash=file_hash,
            total_pages=metadata["total_pages"],
            language=metadata["language"]
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document, True

    except Exception:
        db.rollback()

        if temp_path.exists():
            temp_path.unlink()

        if final_path.exists():
            # Only remove the file if no database record references it.
            referenced = db.query(Document).filter(
                Document.file_hash == file_hash
            ).first()

            if not referenced:
                final_path.unlink()

        raise