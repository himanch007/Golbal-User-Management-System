from fastapi import APIRouter
from fastapi import Depends

from core.dependencies.authorization import require_permissions
from .controllers.assign_roles import router as assign_roles_router
from .controllers.get_user import router as get_user_router
from .controllers.get_user_by_email import router as get_user_by_email_router
from .controllers.list_users import router as list_users_router
from .controllers.user_details import router as user_details_router


api_router = APIRouter()
user_details_api_router = APIRouter()

user_details_api_router.include_router(user_details_router, tags=['user-details'])
api_router.include_router(
    list_users_router,
    tags=['users'],
    dependencies=[Depends(require_permissions('user.manage'))]
)
api_router.include_router(
    get_user_by_email_router,
    tags=['users'],
    dependencies=[Depends(require_permissions('user.manage'))]
)
api_router.include_router(
    get_user_router,
    tags=['users'],
    dependencies=[Depends(require_permissions('user.manage'))]
)
api_router.include_router(
    assign_roles_router,
    tags=['users'],
    dependencies=[Depends(require_permissions('user.assign_roles'))]
)
