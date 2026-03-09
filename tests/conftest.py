import asyncio
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

import app.services.webhook_service as webhook_service
from app.api.deps import get_db
from app.config import settings
from app.db.base import Base
from app.main import app
from app.models import Balance, Merchant


class FakeRedis:
    def __init__(self):
        self.storage = {}

    async def get(self, key):
        return self.storage.get(key)

    async def set(self, key, value, ex=None):
        self.storage[key] = value

    async def flushdb(self):
        self.storage.clear()


@pytest.fixture
async def fake_redis():
    return FakeRedis()


@pytest.fixture(autouse=True)
async def clear_redis(fake_redis):
    await fake_redis.flushdb()


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def engine():
    engine = create_async_engine(
        settings.database_url,
        poolclass=NullPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def db_session(engine):
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as session:
        yield session


@pytest.fixture
async def client(db_session, fake_redis):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    webhook_service.redis_client = fake_redis

    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
async def test_merchant(db_session):
    merchant = Merchant(name="Test Merchant", api_token="test_token")
    db_session.add(merchant)
    await db_session.flush()
    balance = Balance(merchant_id=merchant.id, amount=Decimal("1000.00"))
    db_session.add(balance)
    await db_session.commit()
    return merchant
