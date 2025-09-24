from fastapi import FastAPI

from app.core.config import settings
from app.api import users, wallets, transactions

app = FastAPI(title=settings.APP_NAME)

app.include_router(users.router, prefix=settings.API_V1_PREFIX)
app.include_router(wallets.router, prefix=settings.API_V1_PREFIX)
app.include_router(transactions.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    return {"message": "Async Fintech Wallet System API"}
