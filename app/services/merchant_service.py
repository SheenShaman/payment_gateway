from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Balance, Merchant


class MerchantService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_merchant(self, api_token: str):
        query = await self.db.execute(
            (
                select(Merchant.name, Balance.amount)
                .join(Balance, Balance.merchant_id == Merchant.id)
                .where(Merchant.api_token == api_token)
            )
        )
        result = query.one_or_none()

        if result:
            return {"name": result.name, "balance": result.amount}
        return None
