from fastapi import APIRouter, Query, Request

from core.dependencies.authorization import require_same_organization
from middleware.http_error import Unprocessable
from users.controllers.list_users import serialize_user
from users.models.user import User

router = APIRouter()


@router.get("/by-id", status_code=200)
async def get_user(request: Request, user_id: int = Query(...)):
    user = await User.Model.objects.find_user(user_id=user_id)

    if not user:
        raise Unprocessable(message='User does not exist')

    require_same_organization(user.get('organization_id'), request)

    return {'user': serialize_user(user)}
