import base64
import json
import re
from datetime import date
from decimal import Decimal
from typing import Optional

import anthropic

from app.config import settings
from app.models.schemas import ReceiptExtraction
from .prompts import RECEIPT_EXTRACTION_PROMPT, TEXT_EXPENSE_PROMPT, QUERY_PROMPT

anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

MODEL = "claude-sonnet-4-20250514"


def parse_ai_json(raw: str) -> Optional[dict]:
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def extract_receipt(image_bytes: bytes) -> Optional[ReceiptExtraction]:
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    response = anthropic_client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": image_b64,
                        },
                    },
                    {"type": "text", "text": "Extract the data from this receipt."},
                ],
            }
        ],
        system=RECEIPT_EXTRACTION_PROMPT,
    )

    raw = response.content[0].text
    data = parse_ai_json(raw)
    if data is None:
        return None

    return ReceiptExtraction(
        vendor=data.get("vendor"),
        amount=Decimal(str(data["amount"])),
        currency=data.get("currency", "EUR"),
        date=date.fromisoformat(data["date"]),
        category=data["category"],
        parent_category=data["parent_category"],
        vat=Decimal(str(data["vat"])) if data.get("vat") else None,
        confidence=data.get("confidence", 0.5),
        description=data.get("description"),
    )


def parse_text_expense(text: str) -> Optional[ReceiptExtraction]:
    today = date.today().isoformat()
    prompt = TEXT_EXPENSE_PROMPT.replace("{today}", today)

    response = anthropic_client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": text}],
        system=prompt,
    )

    raw = response.content[0].text
    data = parse_ai_json(raw)
    if data is None:
        return None

    return ReceiptExtraction(
        vendor=data.get("vendor"),
        amount=Decimal(str(data["amount"])),
        currency=data.get("currency", "EUR"),
        date=date.fromisoformat(data.get("date", today)),
        category=data["category"],
        parent_category=data["parent_category"],
        confidence=data.get("confidence", 0.5),
        description=data.get("description"),
    )


def query_expenses(question: str, expenses: list) -> str:
    expense_data = json.dumps(expenses, indent=2, default=str)
    prompt = QUERY_PROMPT.replace("{expense_data}", expense_data)

    response = anthropic_client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": question}],
        system=prompt,
    )

    return response.content[0].text
