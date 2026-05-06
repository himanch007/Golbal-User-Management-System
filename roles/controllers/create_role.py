from fastapi import APIRouter, Request

from core.dependencies.authorization import require_same_organization
from middleware.http_error import Conflict, Unprocessable
from roles.models.role import Role
from roles.validators.create_role import CreateRoleRequestFormat

router = APIRouter()


@router.post("/", status_code=201)
async def create_role(request: Request, request_body: CreateRoleRequestFormat):
    request_data = request_body.dict()
    organization_id = request_data.get('organization_id')

    if 'super_admin' not in request.user_data.get('roles', []):
        user_organization_id = request.user_data.get('organization_id')
        if organization_id is not None:
            require_same_organization(organization_id, request)
        request_data['organization_id'] = user_organization_id
        organization_id = user_organization_id

    existing_role = await Role.Model.objects.find_role(
        key=request_data['key'],
        organization_id=organization_id
    )

    if existing_role:
        raise Conflict(message='Role already exists')

    requested_permissions = request_data.get('permissions', [])
    available_permissions = await Role.Model.objects.get_permissions_by_keys(requested_permissions)
    available_permission_keys = {permission['key'] for permission in available_permissions}
    missing_permissions = sorted(set(requested_permissions) - available_permission_keys)
    if missing_permissions:
        raise Unprocessable(
            message=f"Invalid permissions: {', '.join(missing_permissions)}. Create them first in Permission table."
        )

    request_data['created_by'] = str(request.user_data['_id'])
    request_data['modified_by'] = str(request.user_data['_id'])

    role = await Role.Model.objects.create_role(request_data)

    return {
        'message': 'role has been created',
        'role': {
            'id': role['_id'],
            'name': role['name'],
            'key': role['key'],
            'permissions': role['permissions'],
            'organization_id': role.get('organization_id'),
            'domain': role.get('domain'),
            'is_system': role.get('is_system', False)
        }
    }
