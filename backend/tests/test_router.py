import pytest
from unittest.mock import patch, MagicMock
from uuid import uuid4

from app.adapters.router import _is_query, handle_message
from app.models.schemas import IncomingMessage
from app.models.enums import Platform


class TestIsQuery:
    def test_query_detected(self):
        assert _is_query("how much did I spend this month?") is True
        assert _is_query("show me my total for March") is True
        assert _is_query("what did I spend on groceries?") is True

    def test_expense_not_detected_as_query(self):
        assert _is_query("spent €15 on lunch") is False
        assert _is_query("€23 at Albert Heijn") is False
        assert _is_query("coffee 4 euros") is False


@pytest.mark.asyncio
@patch("app.adapters.router.get_or_create_user")
@patch("app.adapters.router.parse_text_expense")
@patch("app.adapters.router.find_category_by_name")
@patch("app.adapters.router.create_expense")
async def test_handle_text_expense(mock_create, mock_find_cat, mock_parse, mock_user):
    from app.models.schemas import ReceiptExtraction
    from decimal import Decimal
    from datetime import date

    mock_user.return_value = {"id": str(uuid4())}
    mock_parse.return_value = ReceiptExtraction(
        vendor="Wagamama",
        amount=Decimal("15.00"),
        currency="EUR",
        date=date(2026, 4, 9),
        category="Restaurants",
        parent_category="Food & Drink",
        confidence=0.9,
    )
    mock_find_cat.return_value = {"id": str(uuid4()), "name": "Restaurants"}
    mock_create.return_value = {"id": str(uuid4())}

    msg = IncomingMessage(
        user_id="123",
        platform=Platform.TELEGRAM,
        text="spent €15 on lunch at Wagamama",
    )
    mock_db = MagicMock()
    response = await handle_message(msg, mock_db)

    assert "15.00" in response.text
    assert "Wagamama" in response.text
    assert "Restaurants" in response.text
