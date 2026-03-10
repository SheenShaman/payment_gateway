import json
import hmac
import hashlib

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.merchant import Merchant


def generate_signature(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def verify_signature(body: bytes, signature: str, secret: str) -> bool:
    expected = generate_signature(body, secret)
    return hmac.compare_digest(expected, signature)


async def get_current_merchant(
    request: Request,
    db: AsyncSession = Depends(get_db),
    api_token: str = Header(..., alias="X-API-KEY"),
    signature: str = Header(..., alias="X-SIGNATURE"),
) -> Merchant:
    body = await request.body()
    query = select(Merchant).where(Merchant.api_token == api_token)
    result = await db.execute(query)
    merchant = result.scalar_one_or_none()

    if not merchant:
        raise HTTPException(401, "Invalid API key")
    if not verify_signature(body, signature, merchant.api_secret):
        raise HTTPException(401, "Invalid signature")
    return merchant
