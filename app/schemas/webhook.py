from pydantic import BaseModel
from enums import ProviderStatus


class ProviderWebhook(BaseModel):
    id: str
    external_invoice_id: str
    status: ProviderStatus
