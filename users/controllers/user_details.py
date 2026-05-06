from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/", status_code=200)
async def user_details(request: Request):

    user_data = request.user_data

    return user_data
