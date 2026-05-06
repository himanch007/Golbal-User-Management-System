from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AuditMixin:
    created_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    modified_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now
    )
    created_by: Mapped[str] = mapped_column(String(255), nullable=False, default="system")
    modified_by: Mapped[str] = mapped_column(String(255), nullable=False, default="system")


def audit_columns():
    return [
        Column("created_date", DateTime(timezone=True), nullable=False, default=utc_now),
        Column("modified_date", DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now),
        Column("created_by", String(255), nullable=False, default="system"),
        Column("modified_by", String(255), nullable=False, default="system"),
    ]
