import asyncio
import os
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.core.config import settings
from app.db.session import engine, AsyncSessionLocal, Base


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    os.environ["POSTGRES_HOST"] = os.getenv("POSTGRES_HOST", settings.POSTGRES_HOST)
    os.environ["POSTGRES_DB"] = os.getenv("POSTGRES_DB", settings.POSTGRES_DB)
    os.environ["POSTGRES_USER"] = os.getenv("POSTGRES_USER", settings.POSTGRES_USER)
    os.environ["POSTGRES_PASSWORD"] = os.getenv("POSTGRES_PASSWORD", settings.POSTGRES_PASSWORD)
    yield


@pytest.fixture
async def session() -> AsyncSession:
    async with AsyncSessionLocal() as s:
        yield s


@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
