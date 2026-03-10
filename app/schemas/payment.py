from decimal import Decimal

from pydantic import BaseModel


class PaymentCreate(BaseModel):
    external_invoice_id: str
    amount: Decimal


class PaymentResponse(BaseModel):
    id: int
    external_invoice_id: str
    amount: Decimal
    status: str
    provider_payment_id: str
