from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base

if TYPE_CHECKING:
    from db.models.user import User
    from db.models.task import Task


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    source: Mapped[str] = mapped_column(String(16), nullable=False)  # text/voice
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)

    llm_model: Mapped[str] = mapped_column(String(128), nullable=False)
    llm_prompt_version: Mapped[str] = mapped_column(String(32), nullable=False, server_default="v1")

    created_at: Mapped["datetime"] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user: Mapped["User"] = relationship(back_populates="notes")
    tasks: Mapped[list["Task"]] = relationship(back_populates="note")

    __table_args__ = (
        CheckConstraint("source IN ('text','voice')", name="ck_notes_source"),
    )
