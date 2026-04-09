from datetime import date
from typing import Optional
from uuid import UUID

from supabase import Client

from app.models.schemas import ExpenseCreate, ExpenseUpdate


def create_expense(db: Client, user_id: UUID, expense: ExpenseCreate) -> dict:
    data = expense.model_dump(mode="json")
    data["user_id"] = str(user_id)
    result = db.table("expenses").insert(data).execute()
    return result.data[0]


def get_expenses(
    db: Client,
    user_id: UUID,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category_id: Optional[UUID] = None,
    limit: int = 50,
    offset: int = 0,
) -> list:
    query = (
        db.table("expenses")
        .select("*, categories(name, parent_id)")
        .eq("user_id", str(user_id))
        .order("date", desc=True)
        .range(offset, offset + limit - 1)
    )
    if start_date:
        query = query.gte("date", start_date.isoformat())
    if end_date:
        query = query.lte("date", end_date.isoformat())
    if category_id:
        query = query.eq("category_id", str(category_id))

    result = query.execute()
    return result.data


def get_expense_by_id(db: Client, expense_id: UUID) -> Optional[dict]:
    result = (
        db.table("expenses")
        .select("*, categories(name, parent_id)")
        .eq("id", str(expense_id))
        .execute()
    )
    return result.data[0] if result.data else None


def update_expense(db: Client, expense_id: UUID, updates: ExpenseUpdate) -> Optional[dict]:
    data = updates.model_dump(exclude_none=True, mode="json")
    if not data:
        return get_expense_by_id(db, expense_id)
    result = (
        db.table("expenses")
        .update(data)
        .eq("id", str(expense_id))
        .execute()
    )
    return result.data[0] if result.data else None


def delete_expense(db: Client, expense_id: UUID) -> bool:
    result = db.table("expenses").delete().eq("id", str(expense_id)).execute()
    return len(result.data) > 0


def get_monthly_summary(db: Client, user_id: UUID, year: int, month: int) -> dict:
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)

    expenses = (
        db.table("expenses")
        .select("amount, currency, category_id, categories(name, parent_id)")
        .eq("user_id", str(user_id))
        .gte("date", start.isoformat())
        .lt("date", end.isoformat())
        .execute()
    ).data

    total = sum(float(e["amount"]) for e in expenses)

    by_category: dict = {}
    for e in expenses:
        cat_name = e.get("categories", {}).get("name", "Unknown")
        if cat_name not in by_category:
            by_category[cat_name] = {"total": 0.0, "count": 0}
        by_category[cat_name]["total"] += float(e["amount"])
        by_category[cat_name]["count"] += 1

    return {
        "month": f"{year}-{month:02d}",
        "total": round(total, 2),
        "expense_count": len(expenses),
        "by_category": [
            {"category_name": name, "total": round(data["total"], 2), "count": data["count"]}
            for name, data in sorted(by_category.items(), key=lambda x: x[1]["total"], reverse=True)
        ],
    }
