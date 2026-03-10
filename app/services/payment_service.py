from fastapi import Request, HTTPException
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Balance, Payment
from app.schemas.enums import PaymentStatus
from app.services.provider_client import ProviderClient
from app.core.redis import merchant_lock
from app.config import settings


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.provider = ProviderClient()
        self.request = Request

    async def _get_existing_payment(
        self, merchant_id: int, external_invoice_id: str
    ) -> Payment | None:
        query = await self.db.execute(
            select(Payment).where(
                Payment.merchant_id == merchant_id,
                Payment.external_invoice_id == external_invoice_id,
            )
        )
        return query.scalar_one_or_none()

    async def create_payment(
        self, merchant_id: int, external_invoice_id: str, amount: Decimal
    ) -> Payment:
        existing_payment = await self._get_existing_payment(
            merchant_id, external_invoice_id
        )
        if existing_payment:
            raise HTTPException(status_code=400, detail="Payment duplicate")

        async with merchant_lock(str(merchant_id)):
            query = (
                select(Balance)
                .where(Balance.merchant_id == merchant_id)
                .with_for_update()
            )
            result = await self.db.execute(query)
            balance = result.scalar_one()
            if balance.amount < amount:
                raise ValueError("Insufficient balance")
            payment = Payment(
                merchant_id=merchant_id,
                external_invoice_id=external_invoice_id,
                amount=amount,
                status=PaymentStatus.CREATED,
            )

            self.db.add(payment)
            await self.db.commit()
            await self.db.refresh(payment)
        try:
            provider_response = await self.provider.create_payment(
                external_invoice_id=external_invoice_id,
                amount=str(amount),
                callback_url=settings.WEBHOOK_URL,
            )
            payment.provider_payment_id = provider_response["id"]
            payment.status = PaymentStatus.PROCESSING
            await self.db.commit()
            return payment
        except Exception as e:
            payment.status = PaymentStatus.CANCELED
            await self.db.commit()
            raise e
