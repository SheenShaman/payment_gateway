from decimal import Decimal

import pytest

from app.services.merchant_service import MerchantService
from tests.factories import BalanceFactory, MerchantFactory


@pytest.mark.asyncio
async def test_get_merchant_success(db):
    merchant = MerchantFactory(api_token="test_token")
    db.add(merchant)
    await db.flush()
    balance = BalanceFactory(merchant_id=merchant.id)
    db.add(balance)
    await db.flush()

    service = MerchantService(db)
    result = await service.get_merchant(api_token=merchant.api_token)

    assert result["name"] == merchant.name
    assert result["balance"] == Decimal("100")


@pytest.mark.asyncio
async def test_get_merchant_none(db):
    service = MerchantService(db)

    result = await service.get_merchant(api_token="unknown")
    assert result is None
