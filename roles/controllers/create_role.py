import datetime

from fastapi import APIRouter, Request

from middleware.http_error import Conflict
from roles.models.role import Role
from roles.utils.system_roles import merge_role_permissions
from roles.validators.create_role import CreateRoleRequestFormat

router = APIRouter()


@router.post("/", status_code=201)
async def create_role(request: Request, request_body: CreateRoleRequestFormat):
    request_data = request_body.dict()
    organization_id = request_data.get('organization_id')

    existing_role = await Role.Model.objects.find_role(
        key=request_data['key'],
        organization_id=organization_id
    )

    if existing_role:
        raise Conflict(message='Role already exists')

    request_data['permissions'] = merge_role_permissions(
        request_data['key'],
        request_data.get('permissions')
    )

    request_data['metadata'] = {
        'createdOn': datetime.datetime.now(),
        'createdBy': str(request.user_data['_id'])
    }

    role = await Role.Model.objects.create_role(request_data)

    return {
        'message': 'role has been created',
        'role': {
            'id': str(role['_id']),
            'name': role['name'],
            'key': role['key'],
            'permissions': role['permissions'],
            'organization_id': role.get('organization_id'),
            'domain': role.get('domain'),
            'is_system': role.get('is_system', False)
        }
    }
