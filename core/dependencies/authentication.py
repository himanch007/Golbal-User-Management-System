from fastapi import Security
from fastapi.requests import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from middleware.http_error import Unauthorized
from roles.models.role import Role
from users.models.user import User
from users.utils.token import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


async def authentication_dependency(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme)
):
    '''
    Function to check for authentication
    '''
    if credentials is None or credentials.scheme.lower() != 'bearer':
        raise Unauthorized()
    else:
        try:
            payload = await decode_access_token(credentials.credentials)
            user_data = await User.Model.objects.find_user(user_id=payload['id'])
            if not user_data or not user_data.get('is_active', True):
                raise Unauthorized()

            roles = []
            permissions = []
            role_ids = user_data.get('role_ids', [])

            if role_ids:
                roles = await Role.Model.objects.get_roles_by_ids(role_ids)

            user_organization_id = user_data.get('organization_id')
            filtered_roles = [
                role for role in roles
                if role.get('organization_id') in (None, user_organization_id)
            ]
            if len(filtered_roles) != len(roles):
                raise Unauthorized(message='Invalid cross-organization role mapping')

            for role in filtered_roles:
                permissions.extend(role.get('permissions', []))

            user_data.pop('password')
            user_data['role_ids'] = role_ids
            user_data['roles'] = [role.get('key') for role in filtered_roles]
            user_data['permissions'] = sorted(set(permissions))
            setattr(request, 'user_data', user_data)
        except:
            raise Unauthorized()
