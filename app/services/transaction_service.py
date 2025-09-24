from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import Transaction, TransactionStatusEnum
from app.models.wallet import Wallet


async def create_transaction(
    session: AsyncSession,
    *,
    from_wallet_id: Optional[str],
    to_wallet_id: Optional[str],
    amount: Decimal,
) -> Transaction:
    transaction = Transaction(
        from_wallet_id=from_wallet_id,
        to_wallet_id=to_wallet_id,
        amount=amount,
        status=TransactionStatusEnum.PENDING,
    )
    session.add(transaction)
    await session.commit()
    await session.refresh(transaction)
    return transaction


async def get_transaction(session: AsyncSession, tx_id: str) -> Transaction | None:
    result = await session.execute(select(Transaction).where(Transaction.id == tx_id))
    return result.scalar_one_or_none()


async def list_transactions(session: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[Transaction]:
    result = await session.execute(select(Transaction).offset(skip).limit(limit))
    return list(result.scalars().all())


async def process_transaction(session: AsyncSession, tx_id: str) -> Transaction | None:
    tx = await get_transaction(session, tx_id)
    if not tx:
        return None

    # Load wallets
    from_wallet: Wallet | None = None
    to_wallet: Wallet | None = None

    if tx.from_wallet_id is not None:
        from_wallet = (await session.execute(select(Wallet).where(Wallet.id == tx.from_wallet_id))).scalar_one_or_none()
    if tx.to_wallet_id is not None:
        to_wallet = (await session.execute(select(Wallet).where(Wallet.id == tx.to_wallet_id))).scalar_one_or_none()

    amount_dec = Decimal(str(tx.amount))

    try:
        if from_wallet and to_wallet:
            # Transfer
            if from_wallet.currency != to_wallet.currency:
                raise ValueError("Currency mismatch between wallets")
            if Decimal(str(from_wallet.balance)) < amount_dec:
                raise ValueError("Insufficient funds")
            from_wallet.balance = Decimal(str(from_wallet.balance)) - amount_dec
            to_wallet.balance = Decimal(str(to_wallet.balance)) + amount_dec
        elif to_wallet and not from_wallet:
            # Deposit
            to_wallet.balance = Decimal(str(to_wallet.balance)) + amount_dec
        elif from_wallet and not to_wallet:
            # Withdraw
            if Decimal(str(from_wallet.balance)) < amount_dec:
                raise ValueError("Insufficient funds")
            from_wallet.balance = Decimal(str(from_wallet.balance)) - amount_dec
        else:
            raise ValueError("Invalid transaction: both wallets are None")

        tx.status = TransactionStatusEnum.COMPLETED
        await session.commit()
        await session.refresh(tx)
        return tx
    except Exception:
        tx.status = TransactionStatusEnum.FAILED
        await session.commit()
        await session.refresh(tx)
        return tx
