from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.security import get_current_merchant
from app.models.merchant import Merchant
from app.schemas import PaymentCreate, PaymentResponse
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create", response_model=PaymentResponse)
async def create_payment(
    payload: PaymentCreate,
    db: AsyncSession = Depends(get_db),
    merchant: Merchant = Depends(get_current_merchant),
) -> PaymentResponse:
    service = PaymentService(db)

    payment = await service.create_payment(
        merchant_id=merchant.id,
        external_invoice_id=payload.external_invoice_id,
        amount=payload.amount,
    )
    return payment
