from fastapi import APIRouter, Query

from middleware.http_error import Unprocessable
from roles.models.role import Role
from users.models.user import User
from users.validators.assign_roles import AssignRolesRequestFormat

router = APIRouter()


@router.patch("/roles", status_code=200)
async def assign_roles(request_body: AssignRolesRequestFormat, user_id: str = Query(...)):
    user = await User.Model.objects.find_user(user_id=user_id)

    if not user:
        raise Unprocessable(message='User does not exist')

    roles = await Role.Model.objects.get_roles_by_ids(request_body.role_ids)
    if len(roles) != len(request_body.role_ids):
        raise Unprocessable(message='One or more roles are invalid')

    await User.Model.objects.update_user_role_ids(user_id, request_body.role_ids)

    return {'message': 'user roles have been updated'}
