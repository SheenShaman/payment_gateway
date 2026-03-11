from decimal import Decimal

from pydantic import BaseModel


class MerchantResponse(BaseModel):
    name: str
    balance: Decimal
