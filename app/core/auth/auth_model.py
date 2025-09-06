from typing import Optional
from pydantic import BaseModel, validator

class UserModel(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None

    @validator('*', pre=True)
    def check_extra_attributes(cls, v, values, **kwargs):
        for field_name in values:
            if field_name not in cls.__annotations__:
                raise ValueError(f"Extra attribute '{field_name}' not allowed.")
        return v

    class Config:
        extra = 'forbid'