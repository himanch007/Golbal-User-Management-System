from datetime import datetime, timezone
from importlib import import_module
from typing import Optional

from pydantic import validate_call
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from core.database import SessionLocal


def _get_user_orm():
    return import_module("users.models.user").UserORM


def _get_role_orm():
    return import_module("roles.models.role").RoleORM


def serialize_user(user) -> dict:
    return {
        '_id': user.id,
        'name': user.name,
        'email': user.email,
        'password': user.password,
        'role_ids': [role.id for role in getattr(user, 'roles', [])],
        'organization_id': user.organization_id,
        'is_active': user.is_active,
        'created_date': user.created_date.isoformat() if user.created_date else None,
        'modified_date': user.modified_date.isoformat() if user.modified_date else None,
        'created_by': user.created_by,
        'modified_by': user.modified_by
    }


class UserManager:
    @validate_call
    async def find_user(self, email: Optional[str] = None, user_id: Optional[int] = None):
        UserORM = _get_user_orm()

        async with SessionLocal() as session:
            query = select(UserORM).options(selectinload(UserORM.roles))

            if email:
                query = query.where(UserORM.email == email)
            elif user_id:
                query = query.where(UserORM.id == user_id)
            else:
                return {}

            result = await session.execute(query.limit(1))
            user = result.scalar_one_or_none()
            return serialize_user(user) if user else {}

    @validate_call
    async def list_users(self, organization_id: Optional[str] = None):
        UserORM = _get_user_orm()

        async with SessionLocal() as session:
            query = select(UserORM).options(selectinload(UserORM.roles))
            if organization_id:
                query = query.where(UserORM.organization_id == organization_id)

            result = await session.execute(query.order_by(UserORM.name.asc()))
            return [serialize_user(user) for user in result.scalars().all()]

    @validate_call
    async def add_user(self, user: dict):
        RoleORM = _get_role_orm()
        UserORM = _get_user_orm()
        created_by = user.get('created_by') or user.get('email') or 'system'

        async with SessionLocal() as session:
            db_user = UserORM(
                name=user['name'],
                email=user['email'],
                password=user['password'],
                organization_id=user.get('organization_id'),
                is_active=user.get('is_active', True),
                created_by=created_by,
                modified_by=user.get('modified_by', created_by)
            )

            role_ids = user.get('role_ids', [])
            if role_ids:
                roles_result = await session.execute(select(RoleORM).where(RoleORM.id.in_(role_ids)))
                db_user.roles = list(roles_result.scalars().all())

            session.add(db_user)
            await session.commit()
            await session.refresh(db_user, attribute_names=['roles'])
            return serialize_user(db_user)

    @validate_call
    async def update_user_role_ids(self, user_id: int, role_ids: list[int], modified_by: str = 'system'):
        RoleORM = _get_role_orm()
        UserORM = _get_user_orm()

        async with SessionLocal() as session:
            user_result = await session.execute(
                select(UserORM).options(selectinload(UserORM.roles)).where(UserORM.id == user_id)
            )
            user = user_result.scalar_one_or_none()
            if not user:
                return

            roles_result = await session.execute(select(RoleORM).where(RoleORM.id.in_(role_ids)))
            user.roles = list(roles_result.scalars().all())
            user.modified_by = modified_by
            user.modified_date = datetime.now(timezone.utc)
            await session.commit()

    async def count_users(self):
        UserORM = _get_user_orm()

        async with SessionLocal() as session:
            result = await session.execute(select(func.count()).select_from(UserORM))
            return result.scalar_one()
