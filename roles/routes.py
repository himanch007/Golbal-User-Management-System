from fastapi import APIRouter, Depends

from core.dependencies.authorization import require_permissions
from roles.controllers.create_role import router as create_role_router
from roles.controllers.list_roles import router as list_roles_router

api_router = APIRouter()

api_router.include_router(
    list_roles_router,
    tags=['roles'],
    dependencies=[Depends(require_permissions('role.read'))]
)
api_router.include_router(
    create_role_router,
    tags=['roles'],
    dependencies=[Depends(require_permissions('role.manage'))]
)
