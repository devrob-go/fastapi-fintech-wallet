from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID


class TransactionBase(BaseModel):
    amount: float = Field(gt=0)


class TransactionCreate(TransactionBase):
    from_wallet_id: Optional[UUID] = None
    to_wallet_id: Optional[UUID] = None


class TransactionOut(TransactionBase):
    id: UUID
    from_wallet_id: Optional[UUID]
    to_wallet_id: Optional[UUID]
    status: str

    class Config:
        from_attributes = True
