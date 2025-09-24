from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.services.transaction_service import process_transaction

celery_app = Celery(
    "wallet_tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)


@celery_app.task(name="process_transaction_task")
def process_transaction_task(tx_id: int) -> dict:
    async def _inner() -> dict:
        async with AsyncSessionLocal() as session:  # type: AsyncSession
            tx = await process_transaction(session, tx_id)
            return {"id": tx.id, "status": tx.status} if tx else {"error": "not_found"}

    # Run the async function in an event loop (Celery worker is sync)
    import asyncio

    return asyncio.run(_inner())
