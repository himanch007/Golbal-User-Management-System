from pydantic import BaseModel, EmailStr, Field, validator


class BootstrapRequestFormat(BaseModel):
    name: str = Field(..., description='Name of the first platform user')
    email: EmailStr = Field(..., description='Email of the first platform user')
    password: str = Field(..., description='Password for the first platform user')
    reenteredPassword: str = Field(..., description='Repeated password for confirmation')
    organization_id: str | None = Field(
        default=None,
        description='Initial organization identifier, if applicable'
    )
    domain: str | None = Field(
        default=None,
        description='Business domain such as law_firm'
    )
    role_name: str = Field(..., description='Display name of the initial role')
    role_key: str = Field(..., description='Machine key of the initial role, such as super_admin')
    permissions: list[str] = Field(
        default=[],
        description='Permission keys for the initial role. All keys must already exist in the Permission table.'
    )

    @validator('name', 'password', 'reenteredPassword', 'role_name', 'role_key')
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
                'name': 'Platform Owner',
                'email': 'owner@example.com',
                'password': 'StrongPassword123!',
                'reenteredPassword': 'StrongPassword123!',
                'organization_id': 'platform',
                'domain': 'law_firm',
                'role_name': 'Super Admin',
                'role_key': 'super_admin',
                'permissions': []
            }
        }
