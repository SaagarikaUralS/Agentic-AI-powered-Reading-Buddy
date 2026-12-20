from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now():
    return datetime.now(timezone.utc)


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    author: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    file_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    file_format: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    file_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    cover_image_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    total_pages: Mapped[int | None] = mapped_column(
        nullable=True
    )

    language: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )

    projects: Mapped[list["Project"]] = relationship(
        secondary="project_documents",
        back_populates="documents"
    )

    chapters: Mapped[list["Chapter"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="Chapter.chapter_index"
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "file_hash",
            name="uq_document_user_hash"
        ),
    )