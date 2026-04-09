import json
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from app.ai.pipeline import parse_ai_json, extract_receipt, parse_text_expense


class TestParseAiJson:
    def test_parses_clean_json(self):
        raw = '{"vendor": "Albert Heijn", "amount": 23.50}'
        result = parse_ai_json(raw)
        assert result["vendor"] == "Albert Heijn"
        assert result["amount"] == 23.50

    def test_strips_markdown_code_blocks(self):
        raw = '```json\n{"vendor": "AH", "amount": 10}\n```'
        result = parse_ai_json(raw)
        assert result["vendor"] == "AH"

    def test_returns_none_on_invalid(self):
        result = parse_ai_json("not json at all")
        assert result is None


class TestExtractReceipt:
    @patch("app.ai.pipeline.anthropic_client")
    def test_extract_receipt_returns_extraction(self, mock_client):
        mock_response = MagicMock()
        mock_response.content = [MagicMock(
            text=json.dumps({
                "vendor": "Albert Heijn",
                "amount": 23.50,
                "currency": "EUR",
                "date": "2026-04-09",
                "category": "Groceries",
                "parent_category": "Food & Drink",
                "vat": 4.12,
                "confidence": 0.95,
                "description": "Weekly groceries",
            })
        )]
        mock_client.messages.create.return_value = mock_response

        result = extract_receipt(b"fake_image_bytes")
        assert result is not None
        assert result.vendor == "Albert Heijn"
        assert result.amount == Decimal("23.50")
        assert result.category == "Groceries"
        assert result.confidence == 0.95


class TestParseTextExpense:
    @patch("app.ai.pipeline.anthropic_client")
    def test_parse_text_returns_extraction(self, mock_client):
        mock_response = MagicMock()
        mock_response.content = [MagicMock(
            text=json.dumps({
                "vendor": "Wagamama",
                "amount": 15.00,
                "currency": "EUR",
                "date": "2026-04-09",
                "category": "Restaurants",
                "parent_category": "Food & Drink",
                "confidence": 0.9,
                "description": "Lunch",
            })
        )]
        mock_client.messages.create.return_value = mock_response

        result = parse_text_expense("spent €15 on lunch at Wagamama")
        assert result is not None
        assert result.vendor == "Wagamama"
        assert result.category == "Restaurants"
