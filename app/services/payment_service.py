import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Balance, Payment
from app.schemas.enums import Status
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

        payment = Payment(
            merchant_id=merchant_id,
            external_invoice_id=external_invoice_id,
            amount=amount,
            status=Status.CREATED,
        )
        self.db.add(payment)
        await self.db.commit()
        await self.db.refresh(payment)

        asyncio.create_task(self.send_to_provider(payment))
        return payment

    async def send_to_provider(self, payment: Payment):
        await asyncio.sleep(2)

        response = await self.provider.create_payment(
            external_invoice_id=payment.external_invoice_id,
            amount=str(payment.amount),
            callback_url="http://localhost:8000/webhooks/provider",
        )

        payment.provider_payment_id = response["id"]
        payment.status = Status.PROCESSING

        await self.db.commit()
