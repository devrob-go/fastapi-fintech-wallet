from pydantic import BaseModel, EmailStr
from uuid import UUID


class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    full_name: str | None = None


class UserOut(UserBase):
    id: UUID

    class Config:
        from_attributes = True
