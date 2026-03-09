import pytest
from sqlalchemy import select

from app.models import Balance, Payment
from app.schemas.enums import PaymentStatus


@pytest.mark.asyncio
async def test_create_payment(client, test_merchant):
    response = await client.post(
        url="/payments/create",
        headers={"api-key": "test_token"},
        json={
            "external_invoice_id": "inv_1",
            "amount": "10.00",
        },
    )
    data = response.json()
    assert response.status_code == 200
    assert data["status"] == PaymentStatus.CREATED.value


@pytest.mark.asyncio
async def test_webhook_success(client, db_session, test_merchant):
    payment = Payment(
        merchant_id=test_merchant.id,
        external_invoice_id="inv_1",
        amount=100,
        status="CREATED",
    )
    db_session.add(payment)
    await db_session.commit()
    response = await client.post(
        "/webhooks/provider",
        json={
            "id": "id1",
            "external_invoice_id": "inv_1",
            "status": "COMPLETED",
        },
    )
    assert response.status_code == 200

    query_payment = await db_session.execute(
        select(Payment).where(Payment.external_invoice_id == "inv_1")
    )
    payment = query_payment.scalar_one()
    assert payment.status == PaymentStatus.SUCCESS

    query_balance = await db_session.execute(
        select(Balance).where(Balance.merchant_id == test_merchant.id)
    )
    balance = query_balance.scalar_one()
    assert balance.amount == 900
