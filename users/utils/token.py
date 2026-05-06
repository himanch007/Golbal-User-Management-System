from datetime import datetime, timedelta, timezone

import jwt
from core.settings import SECRET_KEY
from roles.models.role import Role


async def get_access_token_payload(user):
    role_ids = user.get('role_ids', [])
    roles = []
    permissions = []

    if role_ids:
        roles = await Role.Model.objects.get_roles_by_ids(role_ids)

    for role in roles:
        permissions.extend(role.get('permissions', []))

    permissions = sorted(set(permissions))
    role_keys = [role.get('key') for role in roles]
    payload = {
        'id': user['_id'],
        'role_ids': role_ids,
        'roles': role_keys,
        'permissions': permissions,
        'exp': datetime.now(timezone.utc) + timedelta(minutes=300),
        'iat': datetime.now(timezone.utc)
    }
    token = jwt.encode(payload, SECRET_KEY)

    return {
        'token': token,
        'user': {
            'id': user['_id'],
            'name': user.get('name'),
            'email': user.get('email'),
            'organization_id': user.get('organization_id'),
            'role_ids': role_ids,
            'roles': role_keys,
            'permissions': permissions,
            'is_active': user.get('is_active', True)
        }
    }


async def get_access_token(user):
    auth_payload = await get_access_token_payload(user)
    return auth_payload['token']

async def decode_access_token(token):
    return jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
