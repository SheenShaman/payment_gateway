import asyncio

from app.db.session import AsyncSessionLocal
from app.models import Balance, Merchant


async def seed():
    async with AsyncSessionLocal() as session:
        merchant = Merchant(
            id=1,
            name="Test Merchant",
            api_token="test_key",
            api_secret="supersecret",
        )
        session.add(merchant)
        await session.commit()

        balance = Balance(merchant_id=1, amount=1000)
        session.add(balance)
        await session.commit()


asyncio.run(seed())
