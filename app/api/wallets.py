from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.schemas.wallet import WalletCreate, WalletOut, WalletUpdate
from app.services import wallet_service
from uuid import UUID

router = APIRouter(prefix="/wallets", tags=["wallets"])


@router.post("/", response_model=WalletOut, status_code=status.HTTP_201_CREATED)
async def create_wallet(wallet_in: WalletCreate, session: AsyncSession = Depends(get_session)):
    wallet = await wallet_service.create_wallet(session, owner_id=str(wallet_in.owner_id), currency=wallet_in.currency)
    return wallet


@router.get("/{wallet_id}", response_model=WalletOut)
async def get_wallet(wallet_id: UUID, session: AsyncSession = Depends(get_session)):
    wallet = await wallet_service.get_wallet(session, str(wallet_id))
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return wallet


@router.get("/", response_model=list[WalletOut])
async def list_wallets(skip: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    return await wallet_service.list_wallets(session, skip=skip, limit=limit)


@router.patch("/{wallet_id}", response_model=WalletOut)
async def update_wallet(wallet_id: UUID, wallet_in: WalletUpdate, session: AsyncSession = Depends(get_session)):
    if wallet_in.currency is None:
        raise HTTPException(status_code=400, detail="Nothing to update")
    wallet = await wallet_service.update_wallet_currency(session, str(wallet_id), currency=wallet_in.currency)
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return wallet


@router.delete("/{wallet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wallet(wallet_id: UUID, session: AsyncSession = Depends(get_session)):
    ok = await wallet_service.delete_wallet(session, str(wallet_id))
    if not ok:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return None
