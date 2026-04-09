from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from supabase import Client

from app.database import get_supabase
from app.api.deps import get_current_user_id
from app.models.schemas import ExpenseCreate, ExpenseUpdate
from app.services.expense_service import (
    create_expense,
    get_expenses,
    get_expense_by_id,
    update_expense,
    delete_expense,
)

router = APIRouter(prefix="/api/expenses", tags=["expenses"])


@router.post("/", response_model=dict)
async def create(
    expense: ExpenseCreate,
    user_id: str = Depends(get_current_user_id),
    db: Client = Depends(get_supabase),
):
    return create_expense(db, UUID(user_id), expense)


@router.get("/", response_model=list)
async def list_expenses(
    user_id: str = Depends(get_current_user_id),
    db: Client = Depends(get_supabase),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    category_id: Optional[UUID] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
):
    return get_expenses(db, UUID(user_id), start_date, end_date, category_id, limit, offset)


@router.get("/{expense_id}", response_model=dict)
async def get(expense_id: UUID, db: Client = Depends(get_supabase)):
    expense = get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.patch("/{expense_id}", response_model=dict)
async def update(expense_id: UUID, updates: ExpenseUpdate, db: Client = Depends(get_supabase)):
    result = update_expense(db, expense_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail="Expense not found")
    return result


@router.delete("/{expense_id}")
async def delete(expense_id: UUID, db: Client = Depends(get_supabase)):
    success = delete_expense(db, expense_id)
    if not success:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"deleted": True}
