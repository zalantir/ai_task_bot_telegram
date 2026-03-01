from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func, CheckConstraint, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base

if TYPE_CHECKING:
    from db.models.note import Note
    from db.models.user import User


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    note_id: Mapped[int | None] = mapped_column(ForeignKey("notes.id", ondelete="SET NULL"), nullable=True, index=True)

    text: Mapped[str] = mapped_column(Text, nullable=False)

    context: Mapped[str | None] = mapped_column(String(16), nullable=True)
    priority: Mapped[str] = mapped_column(String(8), nullable=False, server_default="medium")
    priority_rank: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="2")

    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="open")

    time_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    time_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    time_precision: Mapped[str | None] = mapped_column(String(8), nullable=True)
    time_hint: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)

    user: Mapped["User"] = relationship(back_populates="tasks")
    note: Mapped[Note | None] = relationship(back_populates="tasks")

    __table_args__ = (
        CheckConstraint("priority IN ('low','medium','high')", name="ck_tasks_priority"),
        CheckConstraint("priority_rank IN (1,2,3)", name="ck_tasks_priority_rank"),
        CheckConstraint("status IN ('open','in_progress','done','canceled')", name="ck_tasks_status"),
        CheckConstraint(
            "context IN ('home','work','personal','finance','health','shopping','study','other') OR context IS NULL",
            name="ck_tasks_context"),
        CheckConstraint("time_precision IN ('exact','range','fuzzy') OR time_precision IS NULL",
                        name="ck_tasks_time_precision"),
    )
