import pytest

from sqlalchemy import create_engine, inspect, event
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
import app.models

from app.models.user import User
from app.models.project import Project
from app.models.document import Document
from app.models.chapter import Chapter
from app.models.passage import Passage
from app.models.reading_progress import ReadingProgress
from app.models.bookmarks import Bookmark
from app.models.annotation import Annotation
from app.models.agent import Agent
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.memory_item import MemoryItem


@pytest.fixture
def db_session(tmp_path):

    database_file = tmp_path / "test_reading_buddy.db"

    engine = create_engine(
        f"sqlite:///{database_file.as_posix()}",
        connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    session = TestingSessionLocal()

    yield session

    session.close()
    engine.dispose()


def create_sample_book(db):

    user = User(username="test_reader")
    db.add(user)
    db.flush()

    document = Document(
        user_id=user.id,
        title="The Shining",
        author="Stephen King",
        file_path="test_books/the_shining.epub",
        file_format="epub",
        file_hash="sample_hash_001",
        language="en"
    )

    db.add(document)
    db.commit()

    return user, document


def test_database_tables_exist(db_session):

    inspector = inspect(db_session.bind)

    tables = set(inspector.get_table_names())

    expected_tables = {
        "users",
        "projects",
        "project_documents",
        "documents",
        "chapters",
        "passages",
        "reading_progress",
        "bookmarks",
        "annotations",
        "agents",
        "conversations",
        "messages",
        "memory_items"
    }

    assert expected_tables.issubset(tables)


def test_create_user_and_document(db_session):

    user, document = create_sample_book(db_session)

    assert user.id is not None
    assert document.id is not None
    assert document.title == "The Shining"


def test_book_can_belong_to_multiple_projects(db_session):

    user, document = create_sample_book(db_session)

    project_one = Project(
        user_id=user.id,
        name="Stephen King Collection"
    )

    project_two = Project(
        user_id=user.id,
        name="Psychological Horror"
    )

    project_one.documents.append(document)
    project_two.documents.append(document)

    db_session.add_all([project_one, project_two])
    db_session.commit()

    db_session.refresh(document)

    assert len(document.projects) == 2
    assert len(project_one.documents) == 1
    assert len(project_two.documents) == 1


def test_chapter_and_passage_relationship(db_session):

    user, document = create_sample_book(db_session)

    chapter = Chapter(
        document_id=document.id,
        title="Chapter One",
        chapter_index=1
    )

    db_session.add(chapter)
    db_session.flush()

    passage = Passage(
        chapter_id=chapter.id,
        passage_index=1,
        content="The world had teeth."
    )

    db_session.add(passage)
    db_session.commit()

    db_session.refresh(chapter)

    assert len(chapter.passages) == 1
    assert chapter.passages[0].content == "The world had teeth."


def test_reading_progress(db_session):

    user, document = create_sample_book(db_session)

    progress = ReadingProgress(
        user_id=user.id,
        document_id=document.id,
        page_number=45,
        progress_percentage=25.5
    )

    db_session.add(progress)
    db_session.commit()

    saved_progress = db_session.query(ReadingProgress).first()

    assert saved_progress.page_number == 45
    assert saved_progress.progress_percentage == 25.5


def test_bookmark_and_annotation(db_session):

    user, document = create_sample_book(db_session)

    bookmark = Bookmark(
        document_id=document.id,
        page_number=45,
        label="Interesting passage"
    )

    annotation = Annotation(
        document_id=document.id,
        annotation_type="personal_note",
        source_type="user",
        content="Interesting observation.",
        selected_text="The world had teeth."
    )

    db_session.add_all([bookmark, annotation])
    db_session.commit()

    assert db_session.query(Bookmark).count() == 1
    assert db_session.query(Annotation).count() == 1


def test_conversation_and_message(db_session):

    user, document = create_sample_book(db_session)

    agent = Agent(
        name="Reader",
        description="Discusses books with the reader.",
        system_prompt="You are a thoughtful reading companion."
    )

    db_session.add(agent)
    db_session.flush()

    conversation = Conversation(
        document_id=document.id,
        agent_id=agent.id,
        title="Discussion about The Shining"
    )

    db_session.add(conversation)
    db_session.flush()

    message = Message(
        conversation_id=conversation.id,
        role="user",
        content="What do you think about the protagonist?"
    )

    db_session.add(message)
    db_session.commit()

    db_session.refresh(conversation)

    assert len(conversation.messages) == 1
    assert conversation.messages[0].role == "user"


def test_memory_item(db_session):

    user, document = create_sample_book(db_session)

    memory = MemoryItem(
        document_id=document.id,
        memory_type="user_interpretation",
        source_type="user",
        content="The hotel represents psychological isolation.",
        confidence=0.9
    )

    db_session.add(memory)
    db_session.commit()

    saved_memory = db_session.query(MemoryItem).first()

    assert saved_memory is not None
    assert saved_memory.memory_type == "user_interpretation"


def test_deleting_project_does_not_delete_book(db_session):

    user, document = create_sample_book(db_session)

    project = Project(
        user_id=user.id,
        name="Horror Collection"
    )

    project.documents.append(document)

    db_session.add(project)
    db_session.commit()

    db_session.delete(project)
    db_session.commit()

    saved_document = db_session.query(Document).filter_by(
        id=document.id
    ).first()

    assert saved_document is not None