from unittest.mock import MagicMock, patch
from uuid import uuid4


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@patch("app.api.deps.get_user_by_id")
def test_create_expense(mock_get_user, client, mock_supabase):
    user_id = str(uuid4())
    cat_id = str(uuid4())
    mock_get_user.return_value = {"id": user_id, "display_name": "Test"}

    expense_data = {
        "amount": 23.50,
        "currency": "EUR",
        "vendor": "Albert Heijn",
        "category_id": cat_id,
        "date": "2026-04-09",
        "source": "receipt_photo",
    }

    mock_supabase.table.return_value.insert.return_value.execute.return_value = MagicMock(
        data=[{"id": str(uuid4()), **expense_data, "user_id": user_id}]
    )

    response = client.post(
        "/api/expenses/",
        json=expense_data,
        headers={"x-user-id": user_id},
    )
    assert response.status_code == 200
    assert response.json()["vendor"] == "Albert Heijn"


@patch("app.api.deps.get_user_by_id")
def test_list_expenses(mock_get_user, client, mock_supabase):
    user_id = str(uuid4())
    mock_get_user.return_value = {"id": user_id}
    mock_supabase.table.return_value.select.return_value.eq.return_value.order.return_value.range.return_value.execute.return_value = MagicMock(
        data=[{"id": str(uuid4()), "amount": "10.00", "vendor": "Test"}]
    )

    response = client.get("/api/expenses/", headers={"x-user-id": user_id})
    assert response.status_code == 200
    assert len(response.json()) == 1
