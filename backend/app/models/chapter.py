from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Chapter(Base):
    __tablename__ = "chapters"

    id: Mapped[int] = mapped_column(primary_key=True)

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    chapter_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    source_ref: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True
    )

    start_location: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    end_location: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    document: Mapped["Document"] = relationship(
        back_populates="chapters"
    )

    passages: Mapped[list["Passage"]] = relationship(
        back_populates="chapter",
        cascade="all, delete-orphan",
        order_by="Passage.passage_index"
    )

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chapter_index",
            name="uq_chapter_document_index"
        ),
    )