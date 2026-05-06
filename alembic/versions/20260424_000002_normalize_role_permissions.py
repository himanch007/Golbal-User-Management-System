"""normalize role permissions

Revision ID: 20260424_000002
Revises: 20260420_000001
Create Date: 2026-04-24 00:00:02
"""

from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa


revision = "20260424_000002"
down_revision = "20260420_000001"
branch_labels = None
depends_on = None


role_table = sa.table(
    "Role",
    sa.column("id", sa.Integer()),
    sa.column("permissions", sa.JSON()),
)

permission_table = sa.table(
    "Permission",
    sa.column("id", sa.Integer()),
    sa.column("key", sa.String()),
    sa.column("name", sa.String()),
    sa.column("description", sa.String()),
    sa.column("category", sa.String()),
    sa.column("created_date", sa.DateTime(timezone=True)),
    sa.column("modified_date", sa.DateTime(timezone=True)),
    sa.column("created_by", sa.String()),
    sa.column("modified_by", sa.String()),
)

role_permissions_table = sa.table(
    "Role_permissions",
    sa.column("role_id", sa.Integer()),
    sa.column("permission_id", sa.Integer()),
    sa.column("created_date", sa.DateTime(timezone=True)),
    sa.column("modified_date", sa.DateTime(timezone=True)),
    sa.column("created_by", sa.String()),
    sa.column("modified_by", sa.String()),
)


def _utc_now():
    return datetime.now(timezone.utc)


def _permission_name_from_key(permission_key: str) -> str:
    return permission_key.replace(".", " ").replace("_", " ").title()


def upgrade() -> None:
    op.create_table(
        "Permission",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("key", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("category", sa.String(length=255), nullable=True),
        sa.Column("created_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("modified_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("modified_by", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_Permission_category"), "Permission", ["category"], unique=False)
    op.create_index(op.f("ix_Permission_key"), "Permission", ["key"], unique=True)

    op.create_table(
        "Role_permissions",
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.Column("created_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("modified_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("modified_by", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["permission_id"], ["Permission.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["Role.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("role_id", "permission_id"),
    )

    bind = op.get_bind()
    now = _utc_now()
    permission_ids_by_key: dict[str, int] = {}

    existing_roles = bind.execute(sa.select(role_table.c.id, role_table.c.permissions)).mappings().all()

    for role in existing_roles:
        permission_keys = sorted(set(role["permissions"] or []))
        for permission_key in permission_keys:
            permission_id = permission_ids_by_key.get(permission_key)
            if permission_id is None:
                insert_result = bind.execute(
                    permission_table.insert().values(
                        key=permission_key,
                        name=_permission_name_from_key(permission_key),
                        description=None,
                        category=permission_key.split(".", 1)[0] if "." in permission_key else permission_key,
                        created_date=now,
                        modified_date=now,
                        created_by="migration",
                        modified_by="migration",
                    ).returning(permission_table.c.id)
                )
                permission_id = insert_result.scalar_one()
                permission_ids_by_key[permission_key] = permission_id

            bind.execute(
                role_permissions_table.insert().values(
                    role_id=role["id"],
                    permission_id=permission_id,
                    created_date=now,
                    modified_date=now,
                    created_by="migration",
                    modified_by="migration",
                )
            )

    op.drop_column("Role", "permissions")


def downgrade() -> None:
    op.add_column("Role", sa.Column("permissions", sa.JSON(), nullable=False, server_default="[]"))

    bind = op.get_bind()
    role_permission_rows = bind.execute(
        sa.select(role_permissions_table.c.role_id, permission_table.c.key)
        .select_from(
            role_permissions_table.join(
                permission_table,
                role_permissions_table.c.permission_id == permission_table.c.id
            )
        )
    ).all()

    permissions_by_role: dict[int, list[str]] = {}
    for role_id, permission_key in role_permission_rows:
        permissions_by_role.setdefault(role_id, []).append(permission_key)

    for role_id, permissions in permissions_by_role.items():
        bind.execute(
            role_table.update().where(role_table.c.id == role_id).values(
                permissions=sorted(set(permissions))
            )
        )

    bind.execute(
        role_table.update().where(role_table.c.permissions.is_(None)).values(permissions=[])
    )

    op.alter_column("Role", "permissions", server_default=None)
    op.drop_table("Role_permissions")
    op.drop_index(op.f("ix_Permission_key"), table_name="Permission")
    op.drop_index(op.f("ix_Permission_category"), table_name="Permission")
    op.drop_table("Permission")
