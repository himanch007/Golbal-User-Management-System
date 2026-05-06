from __future__ import annotations

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from core.db_tables import user_roles
from core.db_mixins import AuditMixin
from users.models.managers.user import UserManager


class UserORM(AuditMixin, Base):
    __tablename__ = "User"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    organization_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    roles: Mapped[list["RoleORM"]] = relationship(
        "RoleORM",
        secondary=user_roles,
        back_populates="users"
    )


class User:
    class Model:
        name = 'User'
        objects = UserManager()
