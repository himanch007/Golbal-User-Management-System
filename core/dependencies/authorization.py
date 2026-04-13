from fastapi import Request

from middleware.http_error import Unauthorized


def require_permissions(*required_permissions):
    async def permission_dependency(request: Request):
        user_permissions = request.user_data.get('permissions', [])

        for permission in required_permissions:
            if permission not in user_permissions:
                raise Unauthorized(message='You do not have permission to perform this action')

    return permission_dependency


def require_roles(*required_roles):
    async def role_dependency(request: Request):
        user_roles = request.user_data.get('roles', [])

        for role in required_roles:
            if role in user_roles:
                return

        raise Unauthorized(message='You do not have the required role to access this resource')

    return role_dependency


def require_same_organization(resource_organization_id: str, request: Request):
    if 'super_admin' in request.user_data.get('roles', []):
        return

    user_organization_id = request.user_data.get('organization_id')
    if not user_organization_id or user_organization_id != resource_organization_id:
        raise Unauthorized(message='You do not have access to this organization resource')


def require_same_user(resource_user_id: str, request: Request):
    if 'super_admin' in request.user_data.get('roles', []):
        return

    if str(request.user_data.get('_id')) != str(resource_user_id):
        raise Unauthorized(message='You do not have access to this resource')


def require_case_access(case_data: dict, request: Request):
    user_id = str(request.user_data.get('_id'))
    user_roles = request.user_data.get('roles', [])

    if 'super_admin' in user_roles:
        return

    if 'head_advocate' in user_roles:
        require_same_organization(case_data.get('organization_id'), request)
        return

    if 'lawyer' in user_roles and user_id in [str(lawyer_id) for lawyer_id in case_data.get('lawyer_ids', [])]:
        return

    if 'client' in user_roles and str(case_data.get('client_id')) == user_id:
        return

    raise Unauthorized(message='You do not have access to this case')
