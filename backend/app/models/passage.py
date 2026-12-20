from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Passage(Base):
    __tablename__ = "passages"

    id: Mapped[int] = mapped_column(primary_key=True)

    chapter_id: Mapped[int] = mapped_column(
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False
    )

    passage_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    page_number: Mapped[int | None] = mapped_column(
        nullable=True
    )

    epub_location: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    chapter: Mapped["Chapter"] = relationship(
        back_populates="passages"
    )

    __table_args__ = (
        UniqueConstraint(
            "chapter_id",
            "passage_index",
            name="uq_passage_chapter_index"
        ),
    )