from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def utc_now():
    return datetime.now(timezone.utc)


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    system_prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    model_provider: Mapped[str] = mapped_column(
        String(100),
        default="openrouter"
    )

    model_name: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True
    )

    temperature: Mapped[float] = mapped_column(
        default=0.7
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )