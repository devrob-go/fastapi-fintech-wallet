from __future__ import annotations

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, index=True, default=lambda: str(uuid4()))
    owner_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    currency: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    balance: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False, default=0)

    owner: Mapped["User"] = relationship("User", back_populates="wallets")
    outgoing_transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction", back_populates="from_wallet", foreign_keys="Transaction.from_wallet_id"
    )
    incoming_transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction", back_populates="to_wallet", foreign_keys="Transaction.to_wallet_id"
    )
