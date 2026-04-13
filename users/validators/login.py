from pydantic import BaseModel, EmailStr, Field


class LoginRequestFormat(BaseModel):
    email: EmailStr = Field(..., description='User email address')
    password: str = Field(..., description='User account password')

    class Config:
        json_schema_extra = {
            'example': {
                'email': 'amit@firm.com',
                'password': 'StrongPassword123!'
            }
        }
