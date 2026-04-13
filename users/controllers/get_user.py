from fastapi import APIRouter, Query

from middleware.http_error import Unprocessable
from users.controllers.list_users import serialize_user
from users.models.user import User

router = APIRouter()


@router.get("/by-id", status_code=200)
async def get_user(user_id: str = Query(...)):
    user = await User.Model.objects.find_user(user_id=user_id)

    if not user:
        raise Unprocessable(message='User does not exist')

    return {'user': serialize_user(user)}
