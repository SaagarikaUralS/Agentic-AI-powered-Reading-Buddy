import hashlib

import fitz

from ebooklib import epub, ITEM_DOCUMENT
from bs4 import BeautifulSoup

from pathlib import Path


def generate_stable_id(
    document_hash: str,
    chapter_index: int,
    passage_index: int,
    content: str
) -> str:

    source = (
        f"{document_hash}:"
        f"{chapter_index}:"
        f"{passage_index}:"
        f"{content}"
    )

    return hashlib.sha256(
        source.encode("utf-8")
    ).hexdigest()


def extract_pdf(file_path: Path, document_hash: str):

    chapters = []

    with fitz.open(file_path) as pdf:

        extracted_passages = []

        for page_index, page in enumerate(pdf):

            blocks = page.get_text("blocks", sort=True)

            for block in blocks:

                # Ignore non-text blocks.
                if len(block) < 7 or block[6] != 0:
                    continue

                text = block[4].strip()

                if not text:
                    continue

                # Split larger text blocks into paragraphs.
                paragraphs = [
                    paragraph.strip()
                    for paragraph in text.split("\n\n")
                    if paragraph.strip()
                ]

                for paragraph in paragraphs:

                    extracted_passages.append({
                        "content": paragraph,
                        "page_number": page_index + 1,
                        "epub_location": None,
                        "location_data": {
                            "x0": block[0],
                            "y0": block[1],
                            "x1": block[2],
                            "y1": block[3]
                        }
                    })

        if extracted_passages:

            chapter = {
                "title": "Document Content",
                "chapter_index": 0,
                "source_ref": "pdf",
                "passages": []
            }

            for index, passage in enumerate(
                extracted_passages,
                start=0
            ):

                passage["passage_index"] = index

                passage["stable_id"] = generate_stable_id(
                    document_hash,
                    0,
                    index,
                    passage["content"]
                )

                chapter["passages"].append(passage)

            chapters.append(chapter)

    return chapters


def extract_epub(file_path: Path, document_hash: str):

    book = epub.read_epub(str(file_path))

    chapters = []

    spine_items = book.spine

    for chapter_index, spine_entry in enumerate(spine_items):

        item_id = spine_entry[0]

        item = book.get_item_with_id(item_id)

        if item is None:
            continue

        if item.get_type() != ITEM_DOCUMENT:
            continue

        soup = BeautifulSoup(
            item.get_content(),
            "html.parser"
        )

        # Remove non-reading content.
        for element in soup(["script", "style", "nav"]):
            element.decompose()

        body = soup.find("body") or soup

        heading = body.find(["h1", "h2", "h3"])

        chapter_title = (
            heading.get_text(" ", strip=True)
            if heading
            else f"Chapter {len(chapters) + 1}"
        )

        paragraphs = body.find_all(
            ["p", "blockquote", "li"]
        )

        # Fallback for EPUBs with unusual HTML structures.
        if not paragraphs:

            text = body.get_text("\n", strip=True)

            paragraphs = [
                BeautifulSoup(
                    f"<p>{line}</p>",
                    "html.parser"
                ).p
                for line in text.splitlines()
                if line.strip()
            ]

        chapter = {
            "title": chapter_title,
            "chapter_index": len(chapters),
            "source_ref": item.get_name(),
            "passages": []
        }

        for passage_index, paragraph in enumerate(paragraphs):

            content = paragraph.get_text(
                " ",
                strip=True
            )

            if not content:
                continue

            stable_id = generate_stable_id(
                document_hash,
                len(chapters),
                passage_index,
                content
            )

            chapter["passages"].append({
                "stable_id": stable_id,
                "passage_index": passage_index,
                "content": content,
                "page_number": None,
                "epub_location": (
                    f"{item.get_name()}#paragraph-{passage_index}"
                ),
                "location_data": None
            })

        if chapter["passages"]:
            chapters.append(chapter)

    return chapters


def extract_document(file_path: Path, file_format: str, document_hash: str):

    if file_format == "pdf":
        return extract_pdf(file_path, document_hash)

    if file_format == "epub":
        return extract_epub(file_path, document_hash)

    raise ValueError("Unsupported document format.")