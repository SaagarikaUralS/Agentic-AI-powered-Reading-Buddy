from sqlalchemy.orm import Session
from pathlib import Path

from app.models.document import Document
from app.models.chapter import Chapter
from app.models.passage import Passage

from app.services.document_extractor import extract_document


def process_document(
    db: Session,
    document: Document
):

    file_path = document.file_path

    extracted_chapters = extract_document(
        file_path=Path(file_path),
        file_format=document.file_format,
        document_hash=document.file_hash
    )

    if not extracted_chapters:
        raise ValueError(
            "No readable text could be extracted from this document."
        )

    try:

        # Remove previously extracted structure.
        for existing_chapter in document.chapters:
            db.delete(existing_chapter)

        db.flush()

        total_passages = 0

        for chapter_data in extracted_chapters:

            chapter = Chapter(
                document_id=document.id,
                title=chapter_data["title"],
                chapter_index=chapter_data["chapter_index"],
                source_ref=chapter_data["source_ref"]
            )

            db.add(chapter)
            db.flush()

            for passage_data in chapter_data["passages"]:

                passage = Passage(
                    chapter_id=chapter.id,
                    stable_id=passage_data["stable_id"],
                    passage_index=passage_data["passage_index"],
                    content=passage_data["content"],
                    page_number=passage_data["page_number"],
                    epub_location=passage_data["epub_location"],
                    location_data=passage_data["location_data"]
                )

                db.add(passage)

                total_passages += 1

        db.commit()

        return {
            "document_id": document.id,
            "chapters_extracted": len(extracted_chapters),
            "passages_extracted": total_passages
        }

    except Exception:
        db.rollback()
        raise