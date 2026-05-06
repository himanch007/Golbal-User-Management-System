from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from core.db_mixins import AuditMixin
from core.db_tables import role_permissions


class PermissionORM(AuditMixin, Base):
    __tablename__ = "Permission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    roles: Mapped[list["RoleORM"]] = relationship(
        "RoleORM",
        secondary=role_permissions,
        back_populates="permissions"
    )
