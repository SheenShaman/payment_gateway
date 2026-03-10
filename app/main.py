from fastapi import FastAPI

from app.api.merchants import router as merchants_router
from app.api.payments import router as payments_router
from app.api.webhooks import router as webhooks_router

app = FastAPI(title="Payment Gateway")

app.include_router(payments_router)
app.include_router(webhooks_router)
app.include_router(merchants_router)
