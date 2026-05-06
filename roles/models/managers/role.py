from importlib import import_module
from typing import Optional

from pydantic import validate_call
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from core.database import SessionLocal
from middleware.http_error import Unprocessable


def _get_role_orm():
    return import_module("roles.models.role").RoleORM


def _get_permission_orm():
    return import_module("roles.models.permission").PermissionORM


def serialize_role(role) -> dict:
    return {
        '_id': role.id,
        'name': role.name,
        'key': role.key,
        'permissions': sorted(
            permission.key for permission in getattr(role, 'permissions', []) if permission.key
        ),
        'organization_id': role.organization_id,
        'domain': role.domain,
        'is_system': role.is_system,
        'created_date': role.created_date.isoformat() if role.created_date else None,
        'modified_date': role.modified_date.isoformat() if role.modified_date else None,
        'created_by': role.created_by,
        'modified_by': role.modified_by
    }


class RoleManager:
    async def get_permissions_by_keys(self, permission_keys: list[str]):
        PermissionORM = _get_permission_orm()

        normalized_keys = sorted({key.strip() for key in permission_keys if key and key.strip()})
        if not normalized_keys:
            return []

        async with SessionLocal() as session:
            result = await session.execute(
                select(PermissionORM).where(PermissionORM.key.in_(normalized_keys))
            )
            permissions = result.scalars().all()
            return [
                {
                    '_id': permission.id,
                    'key': permission.key,
                    'name': permission.name,
                    'category': permission.category
                }
                for permission in permissions
            ]

    @validate_call
    async def create_role(self, role: dict):
        RoleORM = _get_role_orm()
        PermissionORM = _get_permission_orm()
        created_by = role.get('created_by', 'system')
        permission_keys = sorted({key.strip() for key in role.get('permissions', []) if key and key.strip()})

        async with SessionLocal() as session:
            permission_result = await session.execute(
                select(PermissionORM).where(PermissionORM.key.in_(permission_keys))
            )
            permissions = list(permission_result.scalars().all())
            available_permission_keys = {permission.key for permission in permissions}
            missing_permissions = sorted(set(permission_keys) - available_permission_keys)
            if missing_permissions:
                raise Unprocessable(
                    message=f"Invalid permissions: {', '.join(missing_permissions)}. Create them first in Permission table."
                )

            db_role = RoleORM(
                name=role['name'],
                key=role['key'],
                organization_id=role.get('organization_id'),
                domain=role.get('domain'),
                is_system=role.get('is_system', False),
                created_by=created_by,
                modified_by=role.get('modified_by', created_by)
            )
            db_role.permissions = permissions
            session.add(db_role)
            await session.commit()
            await session.refresh(db_role, attribute_names=['permissions'])
            return serialize_role(db_role)

    @validate_call
    async def find_role(
        self,
        role_id: Optional[int] = None,
        key: Optional[str] = None,
        organization_id: Optional[str] = None
    ):
        if not any([role_id, key, organization_id]):
            return None

        RoleORM = _get_role_orm()

        async with SessionLocal() as session:
            query = select(RoleORM).options(selectinload(RoleORM.permissions))

            if role_id:
                query = query.where(RoleORM.id == role_id)
            if key:
                query = query.where(RoleORM.key == key)
            if organization_id is not None:
                query = query.where(RoleORM.organization_id == organization_id)

            result = await session.execute(query.limit(1))
            role = result.scalar_one_or_none()
            return serialize_role(role) if role else None

    @validate_call
    async def list_roles(self, organization_id: Optional[str] = None):
        RoleORM = _get_role_orm()

        async with SessionLocal() as session:
            query = select(RoleORM).options(selectinload(RoleORM.permissions))
            if organization_id:
                query = query.where(RoleORM.organization_id == organization_id)

            result = await session.execute(query.order_by(RoleORM.name.asc()))
            return [serialize_role(role) for role in result.scalars().all()]

    @validate_call
    async def get_roles_by_ids(self, role_ids: list[int]):
        if not role_ids:
            return []

        RoleORM = _get_role_orm()

        async with SessionLocal() as session:
            result = await session.execute(
                select(RoleORM).options(selectinload(RoleORM.permissions)).where(RoleORM.id.in_(role_ids))
            )
            roles = result.scalars().all()
            return [serialize_role(role) for role in roles]

    async def count_roles(self):
        RoleORM = _get_role_orm()

        async with SessionLocal() as session:
            result = await session.execute(select(func.count()).select_from(RoleORM))
            return result.scalar_one()
