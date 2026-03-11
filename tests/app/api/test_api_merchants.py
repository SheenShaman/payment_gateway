import pytest


@pytest.mark.asyncio
async def test_get_merchant_success(client, merchant):
    response = await client.get(
        "/api/v1/merchants/one_by_api_key",
        params={"api_token": merchant.api_token},
    )
    data = response.json()

    assert response.status_code == 200
    assert data["name"] == merchant.name
    assert data["balance"] == "100.00"


@pytest.mark.asyncio
async def test_get_merchant_not_found(client, db):
    response = await client.get(
        "/api/v1/merchants/one_by_api_key",
        params={"api_token": "api_token"},
    )

    assert response.json() == {"detail": "Merchant not found"}
    assert response.status_code == 404
