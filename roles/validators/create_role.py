from pydantic import BaseModel, Field, validator


class CreateRoleRequestFormat(BaseModel):
    name: str = Field(..., description='Display name of the role')
    key: str = Field(..., description='Stable machine key for the role, such as head_advocate')
    permissions: list[str] = Field(
        default=[],
        description='Permission keys for this role. Built-in defaults are merged automatically for known system roles.'
    )
    organization_id: str | None = Field(
        default=None,
        description='Firm or organization identifier this role belongs to'
    )
    domain: str | None = Field(
        default=None,
        description='Business domain such as law_firm'
    )
    is_system: bool = Field(
        default=False,
        description='Marks the role as a protected system-defined role'
    )

    @validator('name', 'key')
    def field_is_required(cls, value):
        if value == '':
            raise ValueError('field is required')
        return value

    @validator('permissions')
    def permissions_must_not_be_empty(cls, value):
        return value

    class Config:
        json_schema_extra = {
            'example': {
                'name': 'Head Advocate',
                'key': 'head_advocate',
                'permissions': [],
                'organization_id': 'firm_001',
                'domain': 'law_firm',
                'is_system': True
            }
        }
