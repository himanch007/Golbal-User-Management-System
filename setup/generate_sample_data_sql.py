from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SYSTEM_ROLE_PERMISSIONS = {
    "super_admin": [
        "platform.manage",
        "firm.create",
        "firm.read",
        "firm.update",
        "firm.delete",
        "firm.manage_users",
        "role.read",
        "role.manage",
        "user.assign_roles",
        "user.manage",
        "case.read",
        "case.create",
        "case.update",
        "case.delete",
        "client.read",
        "client.create",
        "client.update",
        "document.read",
        "document.upload",
        "document.delete",
    ],
    "head_advocate": [
        "firm.create",
        "firm.read",
        "firm.update",
        "firm.manage_users",
        "role.read",
        "role.manage",
        "user.assign_roles",
        "user.manage",
        "case.read",
        "case.create",
        "case.update",
        "case.delete",
        "client.read",
        "client.create",
        "client.update",
        "document.read",
        "document.upload",
        "document.delete",
    ],
    "lawyer": [
        "case.read",
        "case.update",
        "document.read",
        "document.upload",
    ],
    "client": [
        "case.read",
        "document.read",
        "document.upload",
    ],
}


def sql_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_users() -> list[dict]:
    users: list[dict] = []

    for idx in range(1, 3):
        users.append(
            {
                "name": f"Super Admin {idx}",
                "email": f"superadmin{idx}@platform.local",
                "organization_id": "platform",
                "role_key": "super_admin",
            }
        )

    for idx in range(1, 3):
        users.append(
            {
                "name": f"Head Advocate {idx}",
                "email": f"headadvocate{idx}@firm001.local",
                "organization_id": "firm_001",
                "role_key": "head_advocate",
            }
        )

    for idx in range(1, 11):
        users.append(
            {
                "name": f"Lawyer {idx}",
                "email": f"lawyer{idx}@firm001.local",
                "organization_id": "firm_001",
                "role_key": "lawyer",
            }
        )

    return users


def render_sql() -> str:
    now = datetime.now(timezone.utc).isoformat()
    password_hash = pwd_context.hash("Password@123")

    role_org_map = {
        "super_admin": "platform",
        "head_advocate": "firm_001",
        "lawyer": "firm_001",
        "client": "firm_001",
    }

    all_permission_keys = sorted(
        {permission for permissions in SYSTEM_ROLE_PERMISSIONS.values() for permission in permissions}
    )

    lines: list[str] = []
    lines.append("-- Generated sample data for Permission/Role/User model")
    lines.append("-- Default password for all sample users: Password@123")
    lines.append("BEGIN;")
    lines.append("")

    lines.append("-- 1) Permissions")
    for permission_key in all_permission_keys:
        category = permission_key.split(".", 1)[0]
        permission_name = permission_key.replace(".", " ").replace("_", " ").title()
        lines.append(
            "INSERT INTO \"Permission\" "
            "(\"key\", \"name\", \"description\", \"category\", \"created_date\", \"modified_date\", \"created_by\", \"modified_by\") "
            f"VALUES ({sql_quote(permission_key)}, {sql_quote(permission_name)}, NULL, {sql_quote(category)}, "
            f"{sql_quote(now)}, {sql_quote(now)}, 'seed_script', 'seed_script') "
            "ON CONFLICT (\"key\") DO NOTHING;"
        )
    lines.append("")

    lines.append("-- 2) Roles")
    for role_key in ["super_admin", "head_advocate", "lawyer", "client"]:
        role_name = role_key.replace("_", " ").title()
        organization_id = role_org_map[role_key]
        lines.append(
            "INSERT INTO \"Role\" "
            "(\"name\", \"key\", \"organization_id\", \"domain\", \"is_system\", \"created_date\", \"modified_date\", \"created_by\", \"modified_by\") "
            f"VALUES ({sql_quote(role_name)}, {sql_quote(role_key)}, {sql_quote(organization_id)}, "
            "'law_firm', TRUE, "
            f"{sql_quote(now)}, {sql_quote(now)}, 'seed_script', 'seed_script') "
            "ON CONFLICT DO NOTHING;"
        )
    lines.append("")

    lines.append("-- 3) Role -> Permission mapping")
    for role_key, permissions in SYSTEM_ROLE_PERMISSIONS.items():
        for permission_key in sorted(set(permissions)):
            lines.append(
                "INSERT INTO \"Role_permissions\" "
                "(\"role_id\", \"permission_id\", \"created_date\", \"modified_date\", \"created_by\", \"modified_by\") "
                "SELECT r.\"id\", p.\"id\", "
                f"{sql_quote(now)}, {sql_quote(now)}, 'seed_script', 'seed_script' "
                "FROM \"Role\" r "
                "JOIN \"Permission\" p ON p.\"key\" = "
                f"{sql_quote(permission_key)} "
                "WHERE r.\"key\" = "
                f"{sql_quote(role_key)} "
                "AND r.\"organization_id\" = "
                f"{sql_quote(role_org_map[role_key])} "
                "ON CONFLICT DO NOTHING;"
            )
    lines.append("")

    lines.append("-- 4) Users")
    for user in build_users():
        lines.append(
            "INSERT INTO \"User\" "
            "(\"name\", \"email\", \"password\", \"organization_id\", \"is_active\", \"created_date\", \"modified_date\", \"created_by\", \"modified_by\") "
            f"VALUES ({sql_quote(user['name'])}, {sql_quote(user['email'])}, {sql_quote(password_hash)}, "
            f"{sql_quote(user['organization_id'])}, TRUE, {sql_quote(now)}, {sql_quote(now)}, 'seed_script', 'seed_script') "
            "ON CONFLICT (\"email\") DO NOTHING;"
        )
    lines.append("")

    lines.append("-- 5) User -> Role mapping")
    for user in build_users():
        lines.append(
            "INSERT INTO \"User_roles\" "
            "(\"user_id\", \"role_id\", \"created_date\", \"modified_date\", \"created_by\", \"modified_by\") "
            "SELECT u.\"id\", r.\"id\", "
            f"{sql_quote(now)}, {sql_quote(now)}, 'seed_script', 'seed_script' "
            "FROM \"User\" u "
            "JOIN \"Role\" r ON r.\"key\" = "
            f"{sql_quote(user['role_key'])} "
            "AND r.\"organization_id\" = "
            f"{sql_quote(user['organization_id'])} "
            "WHERE u.\"email\" = "
            f"{sql_quote(user['email'])} "
            "ON CONFLICT DO NOTHING;"
        )
    lines.append("")

    lines.append("COMMIT;")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    output_path = Path(__file__).with_name("sample_data.sql")
    output_path.write_text(render_sql(), encoding="utf-8")
    print(f"Generated {output_path}")


if __name__ == "__main__":
    main()
