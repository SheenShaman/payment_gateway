import json

import pytest

from app.core.security import generate_signature


def signed_headers(payload: dict, merchant):
    body = json.dumps(payload).encode()

    signature = generate_signature(body, merchant.api_secret)

    return {
        "X-API-KEY": merchant.api_token,
        "X-SIGNATURE": signature,
        "Content-Type": "application/json",
    }, body


@pytest.mark.asyncio
async def test_create_payment_success(client, merchant):
    payload = {"external_invoice_id": "inv_123", "amount": 100}
    headers, body = signed_headers(payload, merchant)
    response = await client.post(
        "/api/v1/payments/create", content=body, headers=headers
    )
    data = response.json()

    assert response.status_code == 200
    assert data["external_invoice_id"] == "inv_123"
    assert data["amount"] == "100.00"


@pytest.mark.asyncio
async def test_create_payment_invalid_signature(client, merchant):
    payload = {"external_invoice_id": "inv_123", "amount": 100}
    body = json.dumps(payload).encode()
    headers = {
        "X-API-KEY": merchant.api_token,
        "X-SIGNATURE": "wrong_signature",
    }
    response = await client.post(
        "/api/v1/payments/create", content=body, headers=headers
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_payment_invalid_api_key(client):
    payload = {"external_invoice_id": "inv_123", "amount": 100}
    body = json.dumps(payload).encode()
    headers = {"X-API-KEY": "wrong_key", "X-SIGNATURE": "fake"}
    response = await client.post(
        "/api/v1/payments/create", content=body, headers=headers
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_payment_missing_signature(client, merchant):
    payload = {"external_invoice_id": "inv_123", "amount": 100}
    response = await client.post(
        "/api/v1/payments/create",
        json=payload,
        headers={"X-API-KEY": merchant.api_token},
    )

    assert response.status_code == 422
