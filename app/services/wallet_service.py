from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wallet import Wallet


async def create_wallet(session: AsyncSession, *, owner_id: str, currency: str) -> Wallet:
    wallet = Wallet(owner_id=owner_id, currency=currency, balance=Decimal("0"))
    session.add(wallet)
    await session.commit()
    await session.refresh(wallet)
    return wallet


async def get_wallet(session: AsyncSession, wallet_id: str) -> Wallet | None:
    result = await session.execute(select(Wallet).where(Wallet.id == wallet_id))
    return result.scalar_one_or_none()


async def list_wallets(session: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[Wallet]:
    result = await session.execute(select(Wallet).offset(skip).limit(limit))
    return list(result.scalars().all())


async def update_wallet_currency(session: AsyncSession, wallet_id: str, currency: str) -> Wallet | None:
    wallet = await get_wallet(session, wallet_id)
    if not wallet:
        return None
    wallet.currency = currency
    await session.commit()
    await session.refresh(wallet)
    return wallet


async def delete_wallet(session: AsyncSession, wallet_id: str) -> bool:
    wallet = await get_wallet(session, wallet_id)
    if not wallet:
        return False
    await session.delete(wallet)
    await session.commit()
    return True
