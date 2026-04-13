from fastapi import APIRouter, Query

from users.models.user import User

router = APIRouter()


def serialize_user(user: dict):
    serialized_user = dict(user)
    serialized_user['_id'] = str(serialized_user['_id'])
    serialized_user.pop('password', None)
    return serialized_user


@router.get("/", status_code=200)
async def list_users(organization_id: str = Query(default=None)):
    users = await User.Model.objects.list_users(organization_id=organization_id)
    return {'users': [serialize_user(user) for user in users]}
