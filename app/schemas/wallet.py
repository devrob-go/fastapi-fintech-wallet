from pydantic import BaseModel, Field
from uuid import UUID


class WalletBase(BaseModel):
    currency: str = Field(min_length=3, max_length=3)


class WalletCreate(WalletBase):
    owner_id: UUID


class WalletUpdate(BaseModel):
    currency: str | None = None


class WalletOut(WalletBase):
    id: UUID
    owner_id: UUID
    balance: float

    class Config:
        from_attributes = True
