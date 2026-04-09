from fastapi import APIRouter, Depends, Query
from supabase import Client
from uuid import UUID

from app.database import get_supabase
from app.api.deps import get_current_user_id
from app.services.expense_service import get_monthly_summary

router = APIRouter(prefix="/api/summaries", tags=["summaries"])


@router.get("/monthly")
async def monthly_summary(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    user_id: str = Depends(get_current_user_id),
    db: Client = Depends(get_supabase),
):
    return get_monthly_summary(db, UUID(user_id), year, month)
