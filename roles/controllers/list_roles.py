from fastapi import APIRouter, Query

from roles.models.role import Role

router = APIRouter()


@router.get("/", status_code=200)
async def list_roles(organization_id: str = Query(default=None)):
    roles = await Role.Model.objects.list_roles(organization_id=organization_id)
    response = []

    for role in roles:
        response.append(
            {
                'id': str(role['_id']),
                'name': role['name'],
                'key': role['key'],
                'permissions': role.get('permissions', []),
                'organization_id': role.get('organization_id'),
                'domain': role.get('domain'),
                'is_system': role.get('is_system', False)
            }
        )

    return {'roles': response}
