from middleware.http_error import Unauthorized
from fastapi.requests import Request
from roles.models.role import Role
from users.models.user import User
from users.utils.token import decode_access_token


async def authentication_dependency(request: Request):
    '''
    Function to check for authentication
    '''
    auth_token = request.headers.get('authorization')

    if auth_token is None:
        raise Unauthorized()
    else:
        try:
            payload = await decode_access_token(auth_token.split()[1])
            user_data = await User.Model.objects.find_user(user_id=payload['id'])
            if not user_data or not user_data.get('is_active', True):
                raise Unauthorized()

            roles = []
            permissions = []
            role_ids = user_data.get('role_ids', [])

            if role_ids:
                roles = await Role.Model.objects.get_roles_by_ids(role_ids)

            for role in roles:
                permissions.extend(role.get('permissions', []))

            user_data.pop('password')
            user_data['role_ids'] = role_ids
            user_data['roles'] = [role.get('key') for role in roles]
            user_data['permissions'] = sorted(set(permissions))
            setattr(request, 'user_data', user_data)
        except:
            raise Unauthorized()
