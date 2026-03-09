import httpx


class ProviderClient:
    async def create_payment(
        self, external_invoice_id: str, amount: str, callback_url: str
    ):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url="http://localhost:8000/provider/payments",
                json={
                    "external_invoice_id": external_invoice_id,
                    "amount": amount,
                    "callback_url": callback_url,
                },
            )
        return response.json()
