from fastapi import APIRouter, Query, Request

from core.dependencies.authorization import require_same_organization
from roles.models.role import Role

router = APIRouter()


@router.get("/", status_code=200)
async def list_roles(request: Request, organization_id: str = Query(default=None)):
    if 'super_admin' not in request.user_data.get('roles', []):
        user_organization_id = request.user_data.get('organization_id')
        if organization_id is not None:
            require_same_organization(organization_id, request)
        organization_id = user_organization_id

    roles = await Role.Model.objects.list_roles(organization_id=organization_id)
    response = []

    for role in roles:
        response.append(
            {
                'id': role['_id'],
                'name': role['name'],
                'key': role['key'],
                'permissions': role.get('permissions', []),
                'organization_id': role.get('organization_id'),
                'domain': role.get('domain'),
                'is_system': role.get('is_system', False)
            }
        )

    return {'roles': response}
