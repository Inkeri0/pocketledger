from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from .enums import ExpenseSource, Platform


# --- Incoming message from any platform ---
class IncomingMessage(BaseModel):
    user_id: str
    platform: Platform
    text: str | None = None
    image: bytes | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# --- AI extraction result ---
class ReceiptExtraction(BaseModel):
    vendor: str | None = None
    amount: Decimal
    currency: str = "EUR"
    date: date
    category: str
    parent_category: str
    vat: Decimal | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    description: str | None = None


# --- Expense ---
class ExpenseCreate(BaseModel):
    amount: Decimal
    currency: str = "EUR"
    vendor: str | None = None
    description: str | None = None
    category_id: UUID
    date: date
    source: ExpenseSource
    receipt_image_url: str | None = None
    ai_confidence: float | None = None
    raw_ai_response: dict | None = None


class ExpenseRead(BaseModel):
    id: UUID
    user_id: UUID
    amount: Decimal
    currency: str
    vendor: str | None
    description: str | None
    category_id: UUID
    category_name: str | None = None
    parent_category_name: str | None = None
    date: date
    source: ExpenseSource
    receipt_image_url: str | None
    ai_confidence: float | None
    created_at: datetime


class ExpenseUpdate(BaseModel):
    amount: Decimal | None = None
    vendor: str | None = None
    description: str | None = None
    category_id: UUID | None = None
    date: date | None = None


# --- Category ---
class CategoryRead(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None
    icon: str | None


class CategoryTree(BaseModel):
    id: UUID
    name: str
    icon: str | None
    children: list["CategoryTree"] = []


# --- User ---
class UserRead(BaseModel):
    id: UUID
    telegram_chat_id: str | None
    whatsapp_phone: str | None
    display_name: str
    currency: str
    created_at: datetime


class UserCreate(BaseModel):
    telegram_chat_id: str | None = None
    whatsapp_phone: str | None = None
    display_name: str
    currency: str = "EUR"


# --- Bot response ---
class BotResponse(BaseModel):
    text: str
    expense: ExpenseRead | None = None


# --- Summary ---
class CategorySummary(BaseModel):
    category_name: str
    parent_category_name: str | None
    total: Decimal
    count: int


class MonthlySummary(BaseModel):
    month: str
    total: Decimal
    by_category: list[CategorySummary]
    expense_count: int
