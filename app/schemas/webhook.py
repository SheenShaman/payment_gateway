from enums import ProviderStatus
from pydantic import BaseModel


class ProviderWebhook(BaseModel):
    id: str
    external_invoice_id: str
    status: ProviderStatus
