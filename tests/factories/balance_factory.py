from decimal import Decimal

import factory

from app.models import Balance


class BalanceFactory(factory.Factory):
    class Meta:
        model = Balance

    merchant_id = None
    amount = Decimal("100")
