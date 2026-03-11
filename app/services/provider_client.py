import asyncio
import uuid

import httpx

from app.config import settings


class ProviderClient:
    def __init__(self):
        self.base_url = settings.PROVIDER_URL

    async def create_payment(
        self, external_invoice_id: str, amount: str, callback_url: str
    ):
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            for attempt in range(3):
                try:
                    response = await client.post(
                        url=f"{self.base_url}/api/v1/payments/",
                        json={
                            "provider_id": str(uuid.uuid4()),
                            "external_invoice_id": external_invoice_id,
                            "amount": amount,
                            "callback_url": callback_url,
                        },
                    )
                    response.raise_for_status()
                    return response.json()
                except (httpx.HTTPStatusError, httpx.RequestError) as exc:
                    if attempt == 2:
                        raise Exception(
                            f"Provider failed after 3 attempts: {exc}"
                        )
                    await asyncio.sleep(1)
            return None
