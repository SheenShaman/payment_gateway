import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models import Balance, Payment
from app.schemas.enums import PaymentStatus
from app.services.provider_client import ProviderClient


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.provider = ProviderClient()

    async def create_payment(
        self, merchant_id: int, external_invoice_id: str, amount: float
    ):
        result = await self.db.execute(
            select(Balance).where(Balance.merchant_id == merchant_id)
        )
        balance = result.scalar_one()
        if balance.amount < amount:
            raise Exception("Insufficient balance")
        query_payment = await self.db.execute(
            select(Payment).where(
                Payment.merchant_id == merchant_id,
                Payment.external_invoice_id == external_invoice_id,
            )
        )
        existing_payment = query_payment.scalar_one_or_none()
        if existing_payment:
            return existing_payment

        payment = Payment(
            merchant_id=merchant_id,
            external_invoice_id=external_invoice_id,
            amount=amount,
            status=PaymentStatus.CREATED,
        )
        self.db.add(payment)
        await self.db.commit()
        await self.db.refresh(payment)

        asyncio.create_task(self.send_to_provider(payment.id))
        return payment

    async def send_to_provider(self, payment_id: int):
        await asyncio.sleep(2)

        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Payment).where(Payment.id == payment_id)
            )
            payment = result.scalar_one()

            response = await self.provider.create_payment(
                external_invoice_id=payment.external_invoice_id,
                amount=str(payment.amount),
                callback_url="http://localhost:8000/webhooks/provider",
            )

            payment.provider_payment_id = response["id"]
            payment.status = PaymentStatus.PROCESSING

            await self.db.commit()
