from datetime import date
from typing import Optional
from uuid import UUID

from supabase import Client

from app.models.schemas import IncomingMessage, BotResponse, ExpenseCreate
from app.models.enums import ExpenseSource, Platform
from app.ai.pipeline import extract_receipt, parse_text_expense, query_expenses
from app.services.expense_service import create_expense, get_expenses
from app.services.category_service import find_category_by_name
from app.services.user_service import get_or_create_user


def _is_query(text: str) -> bool:
    query_signals = [
        "how much", "what did", "total", "summary", "spent on",
        "show me", "list", "average", "compare", "biggest",
        "most expensive", "this month", "last month", "this week",
    ]
    text_lower = text.lower()
    return any(signal in text_lower for signal in query_signals)


async def handle_message(message: IncomingMessage, db: Client) -> BotResponse:
    user = get_or_create_user(
        db,
        telegram_chat_id=message.user_id if message.platform == Platform.TELEGRAM else None,
        whatsapp_phone=message.user_id if message.platform == Platform.WHATSAPP else None,
    )
    user_id = UUID(user["id"])

    if message.image:
        return await _handle_receipt(message, db, user_id)
    elif message.text and _is_query(message.text):
        return await _handle_query(message, db, user_id)
    elif message.text:
        return await _handle_text_expense(message, db, user_id)
    else:
        return BotResponse(text="Please send a receipt photo or describe your expense.")


async def _handle_receipt(message: IncomingMessage, db: Client, user_id: UUID) -> BotResponse:
    extraction = extract_receipt(message.image)
    if extraction is None:
        return BotResponse(text="Sorry, I couldn't read that receipt. Could you try a clearer photo?")

    category = find_category_by_name(db, extraction.category)
    if not category:
        category = find_category_by_name(db, "Uncategorized")

    expense = ExpenseCreate(
        amount=extraction.amount,
        currency=extraction.currency,
        vendor=extraction.vendor,
        description=extraction.description,
        category_id=UUID(category["id"]),
        date=extraction.date,
        source=ExpenseSource.RECEIPT_PHOTO,
        ai_confidence=extraction.confidence,
        raw_ai_response=extraction.model_dump(mode="json"),
    )
    create_expense(db, user_id, expense)

    confidence_note = ""
    if extraction.confidence < 0.7:
        confidence_note = "\n⚠️ I'm not fully confident in this extraction. Please verify the details."

    return BotResponse(
        text=(
            f"✅ {extraction.currency} {extraction.amount:.2f} at {extraction.vendor or 'Unknown'}\n"
            f"📁 {extraction.parent_category} > {extraction.category}\n"
            f"📅 {extraction.date.isoformat()}"
            f"{confidence_note}"
        ),
    )


async def _handle_text_expense(message: IncomingMessage, db: Client, user_id: UUID) -> BotResponse:
    extraction = parse_text_expense(message.text)
    if extraction is None:
        return BotResponse(text="Sorry, I couldn't understand that. Try something like: 'spent €15 on lunch at Wagamama'")

    category = find_category_by_name(db, extraction.category)
    if not category:
        category = find_category_by_name(db, "Uncategorized")

    expense = ExpenseCreate(
        amount=extraction.amount,
        currency=extraction.currency,
        vendor=extraction.vendor,
        description=extraction.description,
        category_id=UUID(category["id"]),
        date=extraction.date,
        source=ExpenseSource.TEXT_INPUT,
        ai_confidence=extraction.confidence,
        raw_ai_response=extraction.model_dump(mode="json"),
    )
    create_expense(db, user_id, expense)

    return BotResponse(
        text=(
            f"✅ {extraction.currency} {extraction.amount:.2f}"
            f"{f' at {extraction.vendor}' if extraction.vendor else ''}\n"
            f"📁 {extraction.parent_category} > {extraction.category}\n"
            f"📅 {extraction.date.isoformat()}"
        ),
    )


async def _handle_query(message: IncomingMessage, db: Client, user_id: UUID) -> BotResponse:
    expenses = get_expenses(db, user_id, limit=100)
    answer = query_expenses(message.text, expenses)
    return BotResponse(text=answer)
