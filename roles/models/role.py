from pydantic import BaseModel, validator

from roles.models.managers.role import RoleManager


class Role(BaseModel):
    name: str
    key: str
    permissions: list[str]
    organization_id: str | None = None
    domain: str | None = None
    is_system: bool = False
    metadata: dict = {}

    @validator('name', 'key')
    def field_is_required(cls, value):
        if value == '':
            raise ValueError('field is required')
        return value

    class Model:
        name = 'Role'
        objects = RoleManager()
