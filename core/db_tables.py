from sqlalchemy import Column, ForeignKey, Integer, Table

from core.database import Base
from core.db_mixins import audit_columns


user_roles = Table(
    "User_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("User.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("Role.id", ondelete="CASCADE"), primary_key=True),
    *audit_columns(),
)


role_permissions = Table(
    "Role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("Role.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("Permission.id", ondelete="CASCADE"), primary_key=True),
    *audit_columns(),
)
