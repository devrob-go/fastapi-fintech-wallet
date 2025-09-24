from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as psql

# revision identifiers, used by Alembic.
revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Ensure uuid-ossp extension exists for uuid_generate_v4 if needed
    op.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";")

    op.create_table(
        "users",
        sa.Column("id", psql.UUID(as_uuid=False), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
    )
    op.create_index("ix_users_id", "users", ["id"])  # for parity with model index
    op.create_index("ix_users_email", "users", ["email"])  # index

    op.create_table(
        "wallets",
        sa.Column("id", psql.UUID(as_uuid=False), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("owner_id", psql.UUID(as_uuid=False), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("balance", sa.Numeric(18, 2), nullable=False, server_default="0"),
    )
    op.create_index("ix_wallets_id", "wallets", ["id"])  # index
    op.create_index("ix_wallets_owner_id", "wallets", ["owner_id"])  # index
    op.create_index("ix_wallets_currency", "wallets", ["currency"])  # index

    # Create enum type if not exists
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'transaction_status') THEN
                CREATE TYPE transaction_status AS ENUM ('PENDING', 'COMPLETED', 'FAILED');
            END IF;
        END$$;
        """
    )

    status_enum_nocreate = psql.ENUM(
        "PENDING", "COMPLETED", "FAILED", name="transaction_status", create_type=False
    )

    op.create_table(
        "transactions",
        sa.Column("id", psql.UUID(as_uuid=False), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("from_wallet_id", psql.UUID(as_uuid=False), sa.ForeignKey("wallets.id", ondelete="SET NULL"), nullable=True),
        sa.Column("to_wallet_id", psql.UUID(as_uuid=False), sa.ForeignKey("wallets.id", ondelete="SET NULL"), nullable=True),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("status", status_enum_nocreate, nullable=False, server_default="PENDING"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_transactions_id", "transactions", ["id"])  # index
    op.create_index("ix_transactions_from_wallet_id", "transactions", ["from_wallet_id"])  # index
    op.create_index("ix_transactions_to_wallet_id", "transactions", ["to_wallet_id"])  # index


def downgrade() -> None:
    op.drop_index("ix_transactions_to_wallet_id", table_name="transactions")
    op.drop_index("ix_transactions_from_wallet_id", table_name="transactions")
    op.drop_index("ix_transactions_id", table_name="transactions")
    op.drop_table("transactions")

    op.drop_index("ix_wallets_currency", table_name="wallets")
    op.drop_index("ix_wallets_owner_id", table_name="wallets")
    op.drop_index("ix_wallets_id", table_name="wallets")
    op.drop_table("wallets")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")

    op.execute("DROP TYPE IF EXISTS transaction_status")
