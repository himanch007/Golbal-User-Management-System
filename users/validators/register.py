from pydantic import BaseModel, EmailStr, Field


class RegisterRequestFormat(BaseModel):
    name: str = Field(..., description='Full name of the user')
    email: EmailStr = Field(..., description='User email address')
    password: str = Field(..., description='Password for the new account')
    reenteredPassword: str = Field(..., description='Repeated password for confirmation')
    role_ids: list[int] = Field(
        default=[],
        description='Reserved for internal use. Public registration must keep this empty.'
    )
    organization_id: str | None = Field(
        default=None,
        description='Organization or firm identifier the user belongs to'
    )

    class Config:
        json_schema_extra = {
            'example': {
                'name': 'Amit Sharma',
                'email': 'amit@firm.com',
                'password': 'StrongPassword123!',
                'reenteredPassword': 'StrongPassword123!',
                'role_ids': [],
                'organization_id': 'firm_001'
            }
        }
