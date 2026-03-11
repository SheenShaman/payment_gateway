from contextlib import asynccontextmanager
from decimal import Decimal

import pytest
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from alembic import command
from app.api.deps import get_db
from app.config import settings
from app.main import app
from app.models import Balance, Merchant
from tests.factories import MerchantFactory, PaymentFactory

engine = create_async_engine(
    settings.TEST_DB_URL, future=True, poolclass=NullPool
)

TestingSessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
)


@pytest.fixture(scope="session", autouse=True)
def migrate_db():
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option(
        "sqlalchemy.url",
        settings.TEST_DB_URL,
    )
    command.upgrade(alembic_cfg, "head")


@pytest.fixture
async def db():
    async with TestingSessionLocal() as session:
        try:
            yield session
        finally:
            await session.rollback()
            await session.close()


@pytest.fixture
async def client(db):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://test"
    ) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def mock_merchant_lock(monkeypatch):
    @asynccontextmanager
    async def fake_lock(*args, **kwargs):
        yield

    monkeypatch.setattr("app.services.payment_service.merchant_lock", fake_lock)


@pytest.fixture(autouse=True)
def mock_redis(monkeypatch):
    class MockRedis:
        def __init__(self):
            self.storage = {}

        async def get(self, key):
            return self.storage.get(key)

        async def set(self, key, value, ex=None):
            self.storage[key] = value

    monkeypatch.setattr(
        "app.services.webhook_service.redis_client", MockRedis()
    )


@pytest.fixture(autouse=True)
def mock_provider(monkeypatch):
    async def fake_create_payment(*args, **kwargs):
        return {
            "id": "prov_123",
            "status": "processing",
        }

    monkeypatch.setattr(
        "app.services.provider_client.ProviderClient.create_payment",
        fake_create_payment,
    )


@pytest.fixture
async def merchant(db):
    merchant = MerchantFactory()
    await db.execute(
        Merchant.__table__.insert().values(
            id=merchant.id,
            name=merchant.name,
            api_token=merchant.api_token,
            api_secret=merchant.api_secret,
        )
    )
    await db.execute(
        Balance.__table__.insert().values(
            merchant_id=merchant.id,
            amount=Decimal(100),
        )
    )
    await db.flush()
    return merchant


@pytest.fixture
async def payment(db, merchant):
    payment = PaymentFactory(merchant_id=merchant.id)
    db.add(payment)
    await db.flush()
    return payment
