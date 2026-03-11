import pytest

from app.schemas.enums import PaymentStatus, ProviderStatus


@pytest.mark.asyncio
async def test_provider_webhook_success(client, db, payment):
    payload = {
        "id": "prov_123",
        "external_invoice_id": payment.external_invoice_id,
        "status": ProviderStatus.COMPLETED.value,
    }
    response = await client.post(
        "/api/v1/webhooks/provider",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    await db.refresh(payment)
    assert payment.status == PaymentStatus.SUCCESS


@pytest.mark.asyncio
async def test_provider_webhook_canceled(client, db, payment):
    payload = {
        "id": "prov_123",
        "external_invoice_id": payment.external_invoice_id,
        "status": ProviderStatus.CANCELED.value,
    }
    response = await client.post(
        "/api/v1/webhooks/provider",
        json=payload,
    )

    assert response.status_code == 200
    await db.refresh(payment)
    assert payment.status == PaymentStatus.CANCELED


@pytest.mark.asyncio
async def test_provider_webhook_invalid_payload(client, payment):
    payload = {
        "external_invoice_id": payment.external_invoice_id,
        "status": PaymentStatus.SUCCESS.value,
    }
    response = await client.post("/api/v1/webhooks/provider", json=payload)

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_provider_webhook_idempotent(client, db, payment):
    payload = {
        "id": "prov_123",
        "external_invoice_id": payment.external_invoice_id,
        "status": ProviderStatus.COMPLETED.value,
    }
    await client.post("/api/v1/webhooks/provider", json=payload)
    response = await client.post("/api/v1/webhooks/provider", json=payload)

    assert response.status_code == 200
    await db.refresh(payment)
    assert payment.status == PaymentStatus.SUCCESS
