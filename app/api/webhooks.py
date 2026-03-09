from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.webhook import ProviderWebhook
from app.services.webhook_service import WebhookService

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/provider")
async def provider_webhook(
    payload: ProviderWebhook,
    db: AsyncSession = Depends(get_db),
):
    service = WebhookService(db)

    await service.handle_provider_webhook(
        provider_payment_id=payload.id,
        external_invoice_id=payload.external_invoice_id,
        status=payload.status,
    )
    return {"status": "ok"}
