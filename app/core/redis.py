from contextlib import asynccontextmanager

import redis.asyncio as redis

from app.config import settings

redis_client = redis.from_url(settings.REDIS_URL)


@asynccontextmanager
async def merchant_lock(merchant_id: str):
    lock_key = f"lock:merchant:{merchant_id}"
    lock = redis_client.lock(lock_key, timeout=5)
    acquired = await lock.acquire(blocking=True)

    try:
        if not acquired:
            raise RuntimeError("Could not acquire lock")
        yield

    finally:
        if await lock.locked():
            await lock.release()
