from app.db.session import SessionLocal

from app.models.document import Document
from app.models.chapter import Chapter
from app.models.passage import Passage


db = SessionLocal()

try:

    documents = db.query(Document).all()

    for document in documents:

        print("\nBOOK:", document.title)

        chapters = db.query(Chapter).filter(
            Chapter.document_id == document.id
        ).order_by(Chapter.chapter_index).all()

        print("CHAPTERS:", len(chapters))

        for chapter in chapters[:5]:

            print("\n", chapter.title)

            passages = db.query(Passage).filter(
                Passage.chapter_id == chapter.id
            ).order_by(Passage.passage_index).limit(3).all()

            for passage in passages:

                print(
                    passage.passage_index,
                    passage.content[:150]
                )

finally:
    db.close()