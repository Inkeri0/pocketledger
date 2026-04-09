from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

from app.models.schemas import ExpenseCreate
from app.models.enums import ExpenseSource
from app.services.expense_service import create_expense, get_monthly_summary


def test_create_expense_calls_insert(mock_supabase):
    user_id = uuid4()
    cat_id = uuid4()
    expense = ExpenseCreate(
        amount=Decimal("23.50"),
        currency="EUR",
        vendor="Albert Heijn",
        category_id=cat_id,
        date=date(2026, 4, 9),
        source=ExpenseSource.RECEIPT_PHOTO,
        ai_confidence=0.95,
    )
    mock_supabase.table.return_value.insert.return_value.execute.return_value = MagicMock(
        data=[{"id": str(uuid4()), **expense.model_dump(mode="json"), "user_id": str(user_id)}]
    )

    result = create_expense(mock_supabase, user_id, expense)
    assert result["vendor"] == "Albert Heijn"
    mock_supabase.table.assert_called_with("expenses")


def test_get_monthly_summary(mock_supabase):
    user_id = uuid4()
    mock_supabase.table.return_value.select.return_value.eq.return_value.gte.return_value.lt.return_value.execute.return_value = MagicMock(
        data=[
            {"amount": "23.50", "currency": "EUR", "category_id": "cat1", "categories": {"name": "Groceries", "parent_id": "p1"}},
            {"amount": "15.00", "currency": "EUR", "category_id": "cat2", "categories": {"name": "Restaurants", "parent_id": "p1"}},
        ]
    )

    result = get_monthly_summary(mock_supabase, user_id, 2026, 4)
    assert result["total"] == 38.50
    assert result["expense_count"] == 2
    assert len(result["by_category"]) == 2
