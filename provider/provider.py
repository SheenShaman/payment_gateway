import asyncio

import httpx
from fastapi import APIRouter

from app.schemas.enums import ProviderStatus
from provider.schemas import ProviderPaymentCreate, ProviderPaymentResponse

router = APIRouter(prefix="/api/v1/payments")


@router.post(
    "/",
    response_model=ProviderPaymentResponse,
    status_code=201,
)
async def create_payment(payload: ProviderPaymentCreate):
    asyncio.create_task(send_webhook(payload))
    return ProviderPaymentResponse(
        id=payload.provider_id,
        external_invoice_id=payload.external_invoice_id,
        amount=payload.amount,
        callback_url=payload.callback_url,
        status=ProviderStatus.CREATED.value,
    )


async def send_webhook(payload: ProviderPaymentCreate):
    await asyncio.sleep(2)
    try:
        async with httpx.AsyncClient(trust_env=False) as client:
            await client.post(
                url=payload.callback_url,
                json={
                    "id": payload.provider_id,
                    "external_invoice_id": payload.external_invoice_id,
                    "status": ProviderStatus.COMPLETED.value,
                },
            )
    except Exception as e:
        print("Webhook failed:", e)
