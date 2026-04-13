SYSTEM_ROLE_PERMISSIONS = {
    'super_admin': [
        'platform.manage',
        'firm.create',
        'firm.read',
        'firm.update',
        'firm.delete',
        'firm.manage_users',
        'role.read',
        'role.manage',
        'user.assign_roles',
        'user.manage',
        'case.read',
        'case.create',
        'case.update',
        'case.delete',
        'client.read',
        'client.create',
        'client.update',
        'document.read',
        'document.upload',
        'document.delete'
    ],
    'head_advocate': [
        'firm.create',
        'firm.read',
        'firm.update',
        'firm.manage_users',
        'role.read',
        'role.manage',
        'user.assign_roles',
        'user.manage',
        'case.read',
        'case.create',
        'case.update',
        'case.delete',
        'client.read',
        'client.create',
        'client.update',
        'document.read',
        'document.upload',
        'document.delete'
    ],
    'lawyer': [
        'case.read',
        'case.update',
        'document.read',
        'document.upload'
    ],
    'client': [
        'case.read',
        'document.read',
        'document.upload'
    ]
}


def get_system_role_permissions(role_key: str):
    return SYSTEM_ROLE_PERMISSIONS.get(role_key, [])


def merge_role_permissions(role_key: str, permissions: list[str] | None = None):
    merged_permissions = list(permissions or [])
    merged_permissions.extend(get_system_role_permissions(role_key))
    return sorted(set(merged_permissions))
