import fitz

from pathlib import Path
from ebooklib import epub


SUPPORTED_FORMATS = {"pdf", "epub"}


def validate_file(file_path: Path, file_format: str):

    if file_format not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported document format.")

    if not file_path.exists():
        raise ValueError("File does not exist.")

    if file_format == "pdf":
        try:
            with fitz.open(file_path) as document:
                if document.page_count == 0:
                    raise ValueError("PDF contains no pages.")

        except Exception as error:
            raise ValueError("Invalid or corrupted PDF file.") from error

    elif file_format == "epub":
        try:
            epub.read_epub(str(file_path))

        except Exception as error:
            raise ValueError("Invalid or corrupted EPUB file.") from error


def extract_metadata(file_path: Path, file_format: str):

    if file_format == "pdf":

        with fitz.open(file_path) as document:

            metadata = document.metadata or {}

            return {
                "title": metadata.get("title") or file_path.stem,
                "author": metadata.get("author") or None,
                "total_pages": document.page_count,
                "language": metadata.get("language") or None
            }

    elif file_format == "epub":

        book = epub.read_epub(str(file_path))

        titles = book.get_metadata("DC", "title")
        authors = book.get_metadata("DC", "creator")
        languages = book.get_metadata("DC", "language")

        return {
            "title": titles[0][0] if titles else file_path.stem,
            "author": authors[0][0] if authors else None,
            "total_pages": None,
            "language": languages[0][0] if languages else None
        }

    raise ValueError("Unsupported document format.")