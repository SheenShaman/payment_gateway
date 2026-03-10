from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas import MerchantResponse
from app.services.merchant_service import MerchantService

router = APIRouter(prefix="/api/v1/merchants")


@router.get("/one_by_api_key", response_model=MerchantResponse)
async def one_by_api_key(
    api_token: str,
    db: AsyncSession = Depends(get_db),
) -> MerchantResponse:
    service = MerchantService(db)
    merchant = await service.get_merchant(api_token=api_token)
    if not merchant:
        raise HTTPException(
            status_code=404,
            detail="Merchant not found"
        )
    return merchant
