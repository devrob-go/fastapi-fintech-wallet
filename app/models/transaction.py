from __future__ import annotations

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4
from sqlalchemy.dialects.postgresql import ENUM as PGEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.wallet import Wallet


class TransactionStatusEnum(str, PyEnum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, index=True, default=lambda: str(uuid4()))
    from_wallet_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("wallets.id", ondelete="SET NULL"), nullable=True, index=True
    )
    to_wallet_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("wallets.id", ondelete="SET NULL"), nullable=True, index=True
    )
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        PGEnum("PENDING", "COMPLETED", "FAILED", name="transaction_status", create_type=False),
        nullable=False,
        default=TransactionStatusEnum.PENDING.value,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    from_wallet: Mapped[Optional["Wallet"]] = relationship(
        "Wallet", foreign_keys=[from_wallet_id], back_populates="outgoing_transactions"
    )
    to_wallet: Mapped[Optional["Wallet"]] = relationship(
        "Wallet", foreign_keys=[to_wallet_id], back_populates="incoming_transactions"
    )
