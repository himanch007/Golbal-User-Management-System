from fastapi import APIRouter

from middleware.http_error import Conflict, Unprocessable
from roles.models.role import Role
from setup.validators.bootstrap import BootstrapRequestFormat
from users.models.user import User
from users.utils.password import get_password_hash
from users.utils.token import get_access_token_payload

router = APIRouter()


@router.post("/", status_code=201)
async def bootstrap(request_body: BootstrapRequestFormat):
    users_count = await User.Model.objects.count_users()
    roles_count = await Role.Model.objects.count_roles()

    if users_count > 0 or roles_count > 0:
        raise Conflict(message='Bootstrap has already been completed')

    request_data = request_body.dict()

    if request_data['password'] != request_data['reenteredPassword']:
        raise Unprocessable("Passwords don't match")

    requested_permissions = request_data.get('permissions', [])
    if not requested_permissions:
        raise Unprocessable(message='Permissions are required for this role')
    available_permissions = await Role.Model.objects.get_permissions_by_keys(requested_permissions)
    available_permission_keys = {permission['key'] for permission in available_permissions}
    missing_permissions = sorted(set(requested_permissions) - available_permission_keys)
    if missing_permissions:
        raise Unprocessable(
            message=f"Invalid permissions: {', '.join(missing_permissions)}. Create them first in Permission table."
        )

    role_data = {
        'name': request_data['role_name'],
        'key': request_data['role_key'],
        'permissions': requested_permissions,
        'organization_id': request_data.get('organization_id'),
        'domain': request_data.get('domain'),
        'is_system': True,
        'created_by': 'bootstrap',
        'modified_by': 'bootstrap'
    }

    role = await Role.Model.objects.create_role(role_data)

    hashed_password = await get_password_hash(request_data['password'])
    user_data = {
        'name': request_data['name'],
        'email': request_data['email'],
        'password': hashed_password,
        'organization_id': request_data.get('organization_id'),
        'role_ids': [role['_id']],
        'is_active': True,
        'created_by': 'bootstrap',
        'modified_by': 'bootstrap'
    }

    user = await User.Model.objects.add_user(user_data)
    auth_payload = await get_access_token_payload(user)

    return {
        'message': 'bootstrap completed successfully',
        'token': auth_payload['token'],
        'user': auth_payload['user']
    }
