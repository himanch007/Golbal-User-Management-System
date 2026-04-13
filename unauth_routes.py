from fastapi import APIRouter

from setup.routes import api_router as setup_router
from users.controllers.register import router as registration_router
from users.controllers.login import router as login_router


api_router = APIRouter()

api_router.include_router(
    registration_router, prefix='/users/register', tags=['register'])
api_router.include_router(login_router, prefix='/users/login', tags=['login'])
api_router.include_router(setup_router, prefix='/setup/bootstrap')
