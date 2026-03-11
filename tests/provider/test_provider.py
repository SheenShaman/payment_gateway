import pytest


@pytest.mark.asyncio
async def test_create_payment_success(client):
    payload = {
        "provider_id": "prov_123",
        "external_invoice_id": "inv_1",
        "amount": "10",
        "callback_url": "http://test/webhook",
    }
    response = await client.post("/api/v1/payments/", json=payload)

    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_payment_invalid_payload(client):
    payload = {"provider_id": "prov_123"}
    response = await client.post("/api/v1/payments/", json=payload)

    assert response.status_code == 422
