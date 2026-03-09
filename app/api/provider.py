import asyncio
import uuid

import httpx
from fastapi import APIRouter
from pydantic import BaseModel

from app.schemas.enums import ProviderStatus

router = APIRouter(prefix="/providers", tags=["Provider"])


class ProviderPaymentCreate(BaseModel):
    external_invoice_id: str
    amount: str
    callback_url: str


class ProviderPaymentResponse(BaseModel):
    id: str
    external_invoice_id: str
    amount: str
    callback_url: str
    status: str


@router.post(
    "/payments",
    response_model=ProviderPaymentResponse,
    status_code=201,
)
async def create_payment(payload: ProviderPaymentCreate):
    provider_id = str(uuid.uuid4())
    asyncio.create_task(send_webhook(provider_id, payload))
    return ProviderPaymentResponse(
        id=provider_id,
        external_invoice_id=payload.external_invoice_id,
        amount=payload.amount,
        callback_url=payload.callback_url,
        status=ProviderStatus.CREATED,
    )


async def send_webhook(provider_id: str, payload: ProviderPaymentCreate):
    await asyncio.sleep(2)
    async with httpx.AsyncClient() as client:
        await client.post(
            url=payload.callback_url,
            json={
                "id": provider_id,
                "external_invoice_id": payload.external_invoice_id,
                "status": ProviderStatus.COMPLETED,
            },
        )
