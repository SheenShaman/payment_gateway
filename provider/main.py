from fastapi import FastAPI

from provider.provider import router

app = FastAPI(title="Provider")

app.include_router(router)
