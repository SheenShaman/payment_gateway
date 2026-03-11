from decimal import Decimal

import factory

from app.models import Payment
from app.schemas.enums import PaymentStatus


class PaymentFactory(factory.Factory):
    class Meta:
        model = Payment

    id = factory.Sequence(lambda n: n + 1)
    merchant_id = factory.Sequence(lambda n: n + 1)
    external_invoice_id = factory.Faker("uuid4")
    provider_payment_id = factory.Faker("uuid4")
    amount = factory.LazyFunction(lambda: Decimal("10.00"))
    status = PaymentStatus.PROCESSING
