from __future__ import annotations

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from core.db_tables import role_permissions, user_roles
from core.db_mixins import AuditMixin
from roles.models.managers.role import RoleManager


class RoleORM(AuditMixin, Base):
    __tablename__ = "Role"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    key: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    organization_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    permissions: Mapped[list["PermissionORM"]] = relationship(
        "PermissionORM",
        secondary=role_permissions,
        back_populates="roles"
    )
    users: Mapped[list["UserORM"]] = relationship(
        "UserORM",
        secondary=user_roles,
        back_populates="roles"
    )


class Role:
    class Model:
        name = 'Role'
        objects = RoleManager()
