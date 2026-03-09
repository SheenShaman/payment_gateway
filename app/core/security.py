from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.merchant import Merchant


async def get_current_merchant(
    api_key: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Merchant:
    result = await db.execute(
        select(Merchant).where(Merchant.api_token == api_key)
    )
    merchant = result.scalar_one_or_none()
    if not merchant:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return merchant
