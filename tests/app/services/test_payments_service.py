from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.services.payment_service import PaymentService
from tests.factories import PaymentFactory


@pytest.mark.asyncio
async def test_get_existing_payment(db, merchant):
    payment = PaymentFactory(
        merchant_id=merchant.id, external_invoice_id="inv_1"
    )
    db.add(payment)
    await db.flush()
    service = PaymentService(db)
    result = await service._get_existing_payment(
        merchant_id=merchant.id,
        external_invoice_id="inv_1",
    )

    assert result.external_invoice_id == "inv_1"


@pytest.mark.asyncio
async def test_create_payment_duplicate(db, merchant):
    payment = PaymentFactory(
        merchant_id=merchant.id, external_invoice_id="dup_inv"
    )
    db.add(payment)
    await db.flush()

    service = PaymentService(db)

    with pytest.raises(HTTPException):
        await service.create_payment(
            merchant_id=merchant.id,
            external_invoice_id="dup_inv",
            amount=Decimal("10"),
        )


@pytest.mark.asyncio
async def test_create_payment_insufficient_balance(db, merchant):
    service = PaymentService(db)

    with pytest.raises(ValueError):
        await service.create_payment(
            merchant_id=merchant.id,
            external_invoice_id="inv_low",
            amount=Decimal("1000"),
        )


@pytest.mark.asyncio
async def test_create_payment_success(db, merchant):
    service = PaymentService(db)

    payment = await service.create_payment(
        merchant_id=merchant.id,
        external_invoice_id="inv_success",
        amount=Decimal("10"),
    )

    assert payment.provider_payment_id == "prov_123"
    assert payment.status.value == "PROCESSING"
