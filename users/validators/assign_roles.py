from pydantic import BaseModel, Field, validator


class AssignRolesRequestFormat(BaseModel):
    role_ids: list[str] = Field(
        ...,
        description='List of role document IDs to assign to the user'
    )

    @validator('role_ids')
    def role_ids_must_not_be_empty(cls, value):
        if len(value) == 0:
            raise ValueError('role ids are required')
        return value

    class Config:
        json_schema_extra = {
            'example': {
                'role_ids': ['680000000000000000000001']
            }
        }
