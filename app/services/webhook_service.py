from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import redis_client
from app.models import Balance, Payment
from app.schemas.enums import ProviderStatus, Status


class WebhookService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def handle_provider_webhook(
        self, provider_payment_id: str, external_invoice_id: str, status: str
    ):
        redis_key = f"webhook:{provider_payment_id}"
        exists = await redis_client.get(redis_key)
        if exists:
            return

        await redis_client.set(redis_key, "1", ex=3600)
        result = await self.db.execute(
            select(Payment).where(
                Payment.external_invoice_id == external_invoice_id
            )
        )
        payment = result.scalar_one_or_none()
        if payment:
            return

        if status == ProviderStatus.COMPLETED:
            async with self.db.begin():
                result = await self.db.execute(
                    select(Balance)
                    .where(Balance.merchant_id == payment.merchant_id)
                    .with_for_update()
                )
                balance = result.scalar_one()
                balance.amount -= payment.amount
                payment.status = Status.SUCCESS
        elif status == ProviderStatus.Canceled:
            payment.status = Status.CANCELED
            await self.db.commit()
