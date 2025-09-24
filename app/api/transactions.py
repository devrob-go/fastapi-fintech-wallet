from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.schemas.transaction import TransactionCreate, TransactionOut
from app.services import transaction_service
from uuid import UUID

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
async def create_transaction(tx_in: TransactionCreate, session: AsyncSession = Depends(get_session)):
    tx = await transaction_service.create_transaction(
        session,
        from_wallet_id=str(tx_in.from_wallet_id) if tx_in.from_wallet_id is not None else None,
        to_wallet_id=str(tx_in.to_wallet_id) if tx_in.to_wallet_id is not None else None,
        amount=Decimal(str(tx_in.amount)),
    )
    return tx


@router.get("/{tx_id}", response_model=TransactionOut)
async def get_transaction(tx_id: UUID, session: AsyncSession = Depends(get_session)):
    tx = await transaction_service.get_transaction(session, str(tx_id))
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.get("/", response_model=list[TransactionOut])
async def list_transactions(skip: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    return await transaction_service.list_transactions(session, skip=skip, limit=limit)


@router.post("/{tx_id}/process", response_model=TransactionOut)
async def process_transaction(tx_id: UUID, session: AsyncSession = Depends(get_session)):
    tx = await transaction_service.process_transaction(session, str(tx_id))
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx
