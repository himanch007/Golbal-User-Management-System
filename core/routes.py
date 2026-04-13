from fastapi import APIRouter

from roles.routes import api_router as role_router
from users.routes import api_router as user_router, user_details_api_router


api_router = APIRouter()

api_router.include_router(user_router, prefix="/users")
api_router.include_router(role_router, prefix="/roles")
api_router.include_router(user_details_api_router, prefix="/user-details")
