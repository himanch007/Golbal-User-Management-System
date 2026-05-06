from fastapi import APIRouter, Query, Request

from core.dependencies.authorization import require_same_organization
from middleware.http_error import Unprocessable
from roles.models.role import Role
from users.models.user import User
from users.validators.assign_roles import AssignRolesRequestFormat

router = APIRouter()


@router.patch("/roles", status_code=200)
async def assign_roles(
    request: Request,
    request_body: AssignRolesRequestFormat,
    user_id: int = Query(...)
):
    user = await User.Model.objects.find_user(user_id=user_id)

    if not user:
        raise Unprocessable(message='User does not exist')

    require_same_organization(user.get('organization_id'), request)

    roles = await Role.Model.objects.get_roles_by_ids(request_body.role_ids)
    if len(roles) != len(request_body.role_ids):
        raise Unprocessable(message='One or more roles are invalid')

    for role in roles:
        require_same_organization(role.get('organization_id'), request)

    await User.Model.objects.update_user_role_ids(
        user_id,
        request_body.role_ids,
        modified_by=str(request.user_data['_id'])
    )

    return {'message': 'user roles have been updated'}
