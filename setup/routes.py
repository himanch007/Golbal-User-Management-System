from fastapi import APIRouter

from setup.controllers.bootstrap import router as bootstrap_router

api_router = APIRouter()

api_router.include_router(
    bootstrap_router,
    tags=['setup']
)
