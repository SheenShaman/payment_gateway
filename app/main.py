from fastapi import FastAPI

from app.api.payments import router as payments_router
from app.api.provider import router as providers_router
from app.api.webhooks import router as webhooks_router

app = FastAPI(title="Payment Gateway")

app.include_router(payments_router)
app.include_router(webhooks_router)
app.include_router(providers_router)
