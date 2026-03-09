import asyncio

import httpx


class ProviderClient:
    async def create_payment(
        self, external_invoice_id: str, amount: str, callback_url: str
    ):
        for _ in range(3):
            try:
                async with httpx.AsyncClient(timeout=5) as client:
                    response = await client.post(
                        url="http://localhost:8000/providers/payments",
                        json={
                            "external_invoice_id": external_invoice_id,
                            "amount": amount,
                            "callback_url": callback_url,
                        },
                    )
                    return response.json()
            except Exception:
                await asyncio.sleep(1)
        raise Exception("Provider unavailable")
