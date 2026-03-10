from pydantic import BaseModel


class ProviderPaymentCreate(BaseModel):
    provider_id: str
    external_invoice_id: str
    amount: str
    callback_url: str


class ProviderPaymentResponse(BaseModel):
    id: str
    external_invoice_id: str
    amount: str
    callback_url: str
    status: str
