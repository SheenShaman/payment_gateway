import pytest

from app.schemas.enums import PaymentStatus, ProviderStatus
from app.services.webhook_service import WebhookService


@pytest.mark.asyncio
async def test_webhook_success(db, merchant, payment):
    service = WebhookService(db)
    await service.handle_provider_webhook(
        provider_payment_id="prov_123",
        external_invoice_id=payment.external_invoice_id,
        status=ProviderStatus.COMPLETED,
    )
    await db.refresh(payment)

    assert payment.status == PaymentStatus.SUCCESS


@pytest.mark.asyncio
async def test_webhook_payment_not_found(db):
    service = WebhookService(db)
    result = await service.handle_provider_webhook(
        provider_payment_id="prov_x",
        external_invoice_id="unknown",
        status=PaymentStatus.SUCCESS,
    )

    assert result is None


@pytest.mark.asyncio
async def test_webhook_payment_canceled(db, payment):
    service = WebhookService(db)
    payment.status = PaymentStatus.CANCELED
    await db.flush()
    await service.handle_provider_webhook(
        provider_payment_id="prov_x",
        external_invoice_id=payment.external_invoice_id,
        status=ProviderStatus.CANCELED,
    )
    await db.refresh(payment)

    assert payment.status == PaymentStatus.CANCELED
