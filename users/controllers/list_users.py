from fastapi import APIRouter, Query, Request

from core.dependencies.authorization import require_same_organization
from users.models.user import User

router = APIRouter()


def serialize_user(user: dict):
    serialized_user = dict(user)
    serialized_user.pop('password', None)
    return serialized_user


@router.get("/", status_code=200)
async def list_users(request: Request, organization_id: str = Query(default=None)):
    if 'super_admin' not in request.user_data.get('roles', []):
        user_organization_id = request.user_data.get('organization_id')
        if organization_id is not None:
            require_same_organization(organization_id, request)
        organization_id = user_organization_id

    users = await User.Model.objects.list_users(organization_id=organization_id)
    return {'users': [serialize_user(user) for user in users]}
