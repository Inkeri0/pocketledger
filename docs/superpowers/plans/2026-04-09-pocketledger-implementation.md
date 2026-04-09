# PocketLedger Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an AI-powered personal bookkeeping assistant with Telegram/WhatsApp bots, a FastAPI backend with Claude AI, and a Next.js web dashboard.

**Architecture:** Unified Message Handler pattern — platform adapters normalize messages into a common schema, a single AI pipeline handles all intelligence (receipt OCR, conversational logging, queries), a REST API serves all clients, Supabase Postgres stores everything.

**Tech Stack:** Python 3.12, FastAPI, Anthropic SDK, python-telegram-bot, Twilio, Supabase (via supabase-py), Next.js 15, TypeScript, Tailwind CSS, shadcn/ui, Docker.

---

## File Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app, lifespan, CORS, router includes
│   ├── config.py                  # Settings via pydantic-settings
│   ├── database.py                # Supabase client singleton
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py             # All Pydantic models (IncomingMessage, BotResponse, Expense, etc.)
│   │   └── enums.py               # ExpenseSource enum, Platform enum
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── categories.py          # Category tree definition + lookup
│   │   ├── prompts.py             # System prompts for each AI mode
│   │   └── pipeline.py            # AI orchestrator: extract_receipt, parse_expense, query_expenses
│   ├── services/
│   │   ├── __init__.py
│   │   ├── expense_service.py     # CRUD + query logic for expenses
│   │   ├── category_service.py    # Category CRUD + tree operations
│   │   └── user_service.py        # User CRUD + get-or-create
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                # Dependency injection (get_db, get_current_user)
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── expenses.py        # /api/expenses CRUD
│   │       ├── categories.py      # /api/categories CRUD
│   │       └── summaries.py       # /api/summaries (monthly, by-category)
│   └── adapters/
│       ├── __init__.py
│       ├── base.py                # Abstract BaseAdapter
│       ├── telegram.py            # Telegram bot adapter
│       ├── whatsapp.py            # WhatsApp/Twilio webhook adapter
│       └── router.py             # Message router: intent detection + dispatch
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # Fixtures: test client, mock db, mock anthropic
│   ├── test_categories.py
│   ├── test_pipeline.py
│   ├── test_expense_service.py
│   ├── test_api_expenses.py
│   ├── test_api_categories.py
│   ├── test_api_summaries.py
│   ├── test_adapters.py
│   └── test_router.py
├── requirements.txt
├── Dockerfile
└── .env.example

dashboard/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                   # Dashboard overview
│   ├── expenses/
│   │   └── page.tsx               # Expense list + filters
│   ├── categories/
│   │   └── page.tsx               # Category tree + spend
│   └── trends/
│       └── page.tsx               # Charts over time
├── components/
│   ├── sidebar.tsx
│   ├── expense-table.tsx
│   ├── category-tree.tsx
│   ├── spend-chart.tsx
│   ├── summary-cards.tsx
│   └── recent-expenses.tsx
├── lib/
│   ├── api.ts                     # Fetch wrapper for FastAPI
│   └── types.ts                   # TypeScript types matching backend schemas
├── package.json
├── tailwind.config.ts
├── tsconfig.json
├── next.config.ts
├── Dockerfile
└── .env.example

# Root files
.gitignore
docker-compose.yml
README.md
supabase/
└── migrations/
    └── 001_initial_schema.sql
```

---

## Task 1: Project Scaffolding & Configuration

**Files:**
- Create: `.gitignore`
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/main.py`
- Create: `backend/app/models/__init__.py`

- [ ] **Step 1: Create .gitignore**

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
.venv/
venv/

# Node
node_modules/
.next/
out/

# Environment
.env
.env.local

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 2: Create backend requirements.txt**

```
fastapi==0.115.12
uvicorn[standard]==0.34.2
anthropic==0.52.0
python-telegram-bot==22.1
twilio==9.6.0
supabase==2.13.0
pydantic-settings==2.8.1
python-multipart==0.0.20
httpx==0.28.1
pytest==8.3.5
pytest-asyncio==0.25.3
pytest-httpx==0.35.0
```

- [ ] **Step 3: Create backend/.env.example**

```
ANTHROPIC_API_KEY=sk-ant-...
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

- [ ] **Step 4: Create backend/app/config.py**

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    supabase_url: str
    supabase_key: str
    telegram_bot_token: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_number: str = ""

    model_config = {"env_file": ".env"}


settings = Settings()
```

- [ ] **Step 5: Create backend/app/main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="PocketLedger",
    description="AI-powered personal bookkeeping assistant",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 6: Create empty __init__.py files**

Create empty `__init__.py` in:
- `backend/app/__init__.py`
- `backend/app/models/__init__.py`
- `backend/app/ai/__init__.py`
- `backend/app/services/__init__.py`
- `backend/app/api/__init__.py`
- `backend/app/api/routes/__init__.py`
- `backend/app/adapters/__init__.py`
- `backend/tests/__init__.py`

- [ ] **Step 7: Set up Python venv and install deps**

Run:
```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

- [ ] **Step 8: Verify the server starts**

Run:
```bash
cd backend && source .venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 &
curl http://localhost:8000/health
```
Expected: `{"status":"ok"}`

Kill the server after verification.

- [ ] **Step 9: Commit**

```bash
git add .gitignore backend/
git commit -m "feat: scaffold backend with FastAPI, config, and health endpoint"
```

---

## Task 2: Pydantic Models & Enums

**Files:**
- Create: `backend/app/models/enums.py`
- Create: `backend/app/models/schemas.py`

- [ ] **Step 1: Create enums**

```python
# backend/app/models/enums.py
from enum import Enum


class ExpenseSource(str, Enum):
    RECEIPT_PHOTO = "receipt_photo"
    TEXT_INPUT = "text_input"
    MANUAL = "manual"


class Platform(str, Enum):
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    WEB = "web"
```

- [ ] **Step 2: Create schemas**

```python
# backend/app/models/schemas.py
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
    category: str  # subcategory name, e.g. "Groceries"
    parent_category: str  # parent name, e.g. "Food & Drink"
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
    month: str  # "2026-04"
    total: Decimal
    by_category: list[CategorySummary]
    expense_count: int
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/models/
git commit -m "feat: add Pydantic models and enums for expenses, categories, users"
```

---

## Task 3: Database Setup & Supabase Migration

**Files:**
- Create: `supabase/migrations/001_initial_schema.sql`
- Create: `backend/app/database.py`

- [ ] **Step 1: Write the SQL migration**

```sql
-- supabase/migrations/001_initial_schema.sql

-- Enable UUID generation
create extension if not exists "uuid-ossp";

-- Users
create table users (
    id uuid primary key default uuid_generate_v4(),
    telegram_chat_id text unique,
    whatsapp_phone text unique,
    display_name text not null,
    currency text not null default 'EUR',
    created_at timestamptz not null default now()
);

-- Categories (self-referencing for hierarchy)
create table categories (
    id uuid primary key default uuid_generate_v4(),
    name text not null,
    parent_id uuid references categories(id),
    icon text,
    unique(name, parent_id)
);

-- Expense source enum
create type expense_source as enum ('receipt_photo', 'text_input', 'manual');

-- Expenses
create table expenses (
    id uuid primary key default uuid_generate_v4(),
    user_id uuid not null references users(id) on delete cascade,
    amount decimal(12,2) not null,
    currency text not null default 'EUR',
    vendor text,
    description text,
    category_id uuid not null references categories(id),
    date date not null,
    source expense_source not null,
    receipt_image_url text,
    ai_confidence real,
    raw_ai_response jsonb,
    created_at timestamptz not null default now()
);

-- Budgets (future-ready)
create table budgets (
    id uuid primary key default uuid_generate_v4(),
    user_id uuid not null references users(id) on delete cascade,
    category_id uuid not null references categories(id),
    monthly_limit decimal(12,2) not null,
    currency text not null default 'EUR',
    unique(user_id, category_id)
);

-- Indexes
create index idx_expenses_user_id on expenses(user_id);
create index idx_expenses_date on expenses(date);
create index idx_expenses_category_id on expenses(category_id);
create index idx_categories_parent_id on categories(parent_id);

-- Seed categories
insert into categories (name, parent_id, icon) values
    ('Food & Drink', null, '🍕'),
    ('Transport', null, '🚗'),
    ('Housing', null, '🏠'),
    ('Shopping', null, '🛍️'),
    ('Entertainment', null, '🎬'),
    ('Health', null, '💊'),
    ('Finance', null, '💰'),
    ('Education', null, '📚'),
    ('Other', null, '📦');

-- Subcategories (using subquery for parent lookup)
insert into categories (name, parent_id, icon)
select sub.name, p.id, sub.icon
from (values
    ('Groceries', 'Food & Drink', '🥦'),
    ('Restaurants', 'Food & Drink', '🍽️'),
    ('Coffee & Snacks', 'Food & Drink', '☕'),
    ('Delivery', 'Food & Drink', '📦'),
    ('Fuel', 'Transport', '⛽'),
    ('Public Transit', 'Transport', '🚌'),
    ('Taxi / Ride-share', 'Transport', '🚕'),
    ('Parking', 'Transport', '🅿️'),
    ('Rent / Mortgage', 'Housing', '🔑'),
    ('Utilities', 'Housing', '💡'),
    ('Maintenance', 'Housing', '🔧'),
    ('Clothing', 'Shopping', '👕'),
    ('Electronics', 'Shopping', '💻'),
    ('Home & Garden', 'Shopping', '🌱'),
    ('Subscriptions', 'Entertainment', '📱'),
    ('Events & Activities', 'Entertainment', '🎭'),
    ('Books & Media', 'Entertainment', '📖'),
    ('Pharmacy', 'Health', '💊'),
    ('Doctor / Dentist', 'Health', '🏥'),
    ('Fitness', 'Health', '🏋️'),
    ('Insurance', 'Finance', '🛡️'),
    ('Taxes', 'Finance', '📋'),
    ('Bank Fees', 'Finance', '🏦'),
    ('Courses', 'Education', '🎓'),
    ('Software / Tools', 'Education', '🛠️'),
    ('Gifts', 'Other', '🎁'),
    ('Donations', 'Other', '❤️'),
    ('Uncategorized', 'Other', '❓')
) as sub(name, parent_name, icon)
join categories p on p.name = sub.parent_name;
```

- [ ] **Step 2: Create database.py**

```python
# backend/app/database.py
from supabase import create_client, Client

from .config import settings

_client: Client | None = None


def get_supabase() -> Client:
    global _client
    if _client is None:
        _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client
```

- [ ] **Step 3: Run the migration against Supabase**

Go to Supabase dashboard → SQL Editor → paste and run `001_initial_schema.sql`.
Or use Supabase CLI:
```bash
supabase db push
```

- [ ] **Step 4: Commit**

```bash
git add supabase/ backend/app/database.py
git commit -m "feat: add Supabase schema migration with categories seed data"
```

---

## Task 4: Category Service & Tree

**Files:**
- Create: `backend/app/ai/categories.py`
- Create: `backend/app/services/category_service.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_categories.py`

- [ ] **Step 1: Create category tree definition**

```python
# backend/app/ai/categories.py

CATEGORY_TREE: dict[str, list[str]] = {
    "Food & Drink": ["Groceries", "Restaurants", "Coffee & Snacks", "Delivery"],
    "Transport": ["Fuel", "Public Transit", "Taxi / Ride-share", "Parking"],
    "Housing": ["Rent / Mortgage", "Utilities", "Maintenance"],
    "Shopping": ["Clothing", "Electronics", "Home & Garden"],
    "Entertainment": ["Subscriptions", "Events & Activities", "Books & Media"],
    "Health": ["Pharmacy", "Doctor / Dentist", "Fitness"],
    "Finance": ["Insurance", "Taxes", "Bank Fees"],
    "Education": ["Courses", "Software / Tools"],
    "Other": ["Gifts", "Donations", "Uncategorized"],
}

# Flat list of all valid subcategory names for prompt injection
ALL_SUBCATEGORIES: list[str] = [
    sub for subs in CATEGORY_TREE.values() for sub in subs
]


def get_parent_category(subcategory: str) -> str | None:
    """Given a subcategory name, return its parent category name."""
    for parent, children in CATEGORY_TREE.items():
        if subcategory in children:
            return parent
    return None


def format_category_tree_for_prompt() -> str:
    """Format the category tree as a string for inclusion in AI prompts."""
    lines = []
    for parent, children in CATEGORY_TREE.items():
        lines.append(f"{parent}")
        for child in children:
            lines.append(f"  - {child}")
    return "\n".join(lines)
```

- [ ] **Step 2: Create test fixtures**

```python
# backend/tests/conftest.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from fastapi.testclient import TestClient

from app.main import app
from app.database import get_supabase


@pytest.fixture
def mock_supabase():
    """Mock Supabase client for unit tests."""
    mock = MagicMock()
    mock.table.return_value = mock
    mock.select.return_value = mock
    mock.insert.return_value = mock
    mock.update.return_value = mock
    mock.delete.return_value = mock
    mock.eq.return_value = mock
    mock.is_.return_value = mock
    mock.execute.return_value = MagicMock(data=[])
    return mock


@pytest.fixture
def client(mock_supabase):
    """Test client with mocked Supabase."""
    app.dependency_overrides[get_supabase] = lambda: mock_supabase
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

- [ ] **Step 3: Write category tests**

```python
# backend/tests/test_categories.py
from app.ai.categories import (
    get_parent_category,
    format_category_tree_for_prompt,
    ALL_SUBCATEGORIES,
    CATEGORY_TREE,
)


def test_get_parent_category_valid():
    assert get_parent_category("Groceries") == "Food & Drink"
    assert get_parent_category("Fuel") == "Transport"
    assert get_parent_category("Subscriptions") == "Entertainment"


def test_get_parent_category_invalid():
    assert get_parent_category("Nonexistent") is None


def test_all_subcategories_complete():
    total = sum(len(children) for children in CATEGORY_TREE.values())
    assert len(ALL_SUBCATEGORIES) == total


def test_format_category_tree_contains_all_parents():
    tree_str = format_category_tree_for_prompt()
    for parent in CATEGORY_TREE:
        assert parent in tree_str


def test_format_category_tree_contains_all_children():
    tree_str = format_category_tree_for_prompt()
    for children in CATEGORY_TREE.values():
        for child in children:
            assert child in tree_str
```

- [ ] **Step 4: Run tests**

Run:
```bash
cd backend && source .venv/bin/activate && pytest tests/test_categories.py -v
```
Expected: All 5 tests PASS

- [ ] **Step 5: Create category service**

```python
# backend/app/services/category_service.py
from uuid import UUID

from supabase import Client


def get_all_categories(db: Client) -> list[dict]:
    """Get all categories from the database."""
    result = db.table("categories").select("*").execute()
    return result.data


def get_category_tree(db: Client) -> list[dict]:
    """Get categories organized as a tree (parents with children)."""
    all_cats = get_all_categories(db)
    parents = [c for c in all_cats if c["parent_id"] is None]
    tree = []
    for parent in parents:
        children = [c for c in all_cats if c["parent_id"] == parent["id"]]
        tree.append({**parent, "children": children})
    return tree


def find_category_by_name(db: Client, name: str) -> dict | None:
    """Find a category by its exact name."""
    result = (
        db.table("categories")
        .select("*")
        .eq("name", name)
        .execute()
    )
    return result.data[0] if result.data else None


def get_category_with_parent(db: Client, category_id: UUID) -> dict | None:
    """Get a category and its parent name."""
    result = (
        db.table("categories")
        .select("*, parent:categories!parent_id(name)")
        .eq("id", str(category_id))
        .execute()
    )
    if not result.data:
        return None
    cat = result.data[0]
    cat["parent_name"] = cat.get("parent", {}).get("name") if cat.get("parent") else None
    return cat
```

- [ ] **Step 6: Commit**

```bash
git add backend/app/ai/categories.py backend/app/services/category_service.py backend/tests/
git commit -m "feat: add category tree, category service, and tests"
```

---

## Task 5: AI Pipeline — Prompts

**Files:**
- Create: `backend/app/ai/prompts.py`

- [ ] **Step 1: Create prompts module**

```python
# backend/app/ai/prompts.py
from .categories import format_category_tree_for_prompt

CATEGORY_TREE_STR = format_category_tree_for_prompt()

RECEIPT_EXTRACTION_PROMPT = f"""You are a receipt data extraction assistant. Analyze the receipt image and extract structured data.

Return a JSON object with these exact fields:
- vendor: string (store/restaurant name)
- amount: number (total amount paid)
- currency: string (3-letter code, e.g. "EUR", "USD")
- date: string (YYYY-MM-DD format)
- category: string (must be one of the subcategories below)
- parent_category: string (the parent of the chosen subcategory)
- vat: number or null (VAT amount if visible)
- confidence: number between 0 and 1 (how confident you are in the extraction)
- description: string or null (brief description of what was purchased)

Choose the category from this hierarchy. Pick the most specific subcategory:

{CATEGORY_TREE_STR}

Rules:
- Return ONLY valid JSON, no markdown formatting or code blocks
- If you cannot read a field clearly, make your best guess and lower the confidence
- The date should be the date on the receipt, not today's date
- Amount should be the total/final amount paid
- Currency should match what's on the receipt"""

TEXT_EXPENSE_PROMPT = f"""You are a personal finance assistant. The user is logging an expense via text message. Parse their message and extract structured data.

Return a JSON object with these exact fields:
- vendor: string or null (if mentioned)
- amount: number (the amount spent)
- currency: string (3-letter code, default "EUR" if not specified)
- date: string (YYYY-MM-DD format, use today's date if not specified: {{today}})
- category: string (must be one of the subcategories below)
- parent_category: string (the parent of the chosen subcategory)
- confidence: number between 0 and 1
- description: string or null

Choose the category from this hierarchy:

{CATEGORY_TREE_STR}

Rules:
- Return ONLY valid JSON, no markdown formatting or code blocks
- If the user doesn't specify a currency, default to EUR
- If the user doesn't specify a date, use today's date
- Be generous with interpretation — "lunch" maps to Restaurants, "uber" maps to Taxi / Ride-share"""

QUERY_PROMPT = """You are a personal finance assistant. The user is asking a question about their spending. Answer based on the expense data provided below.

User's expense data:
{expense_data}

Rules:
- Be concise and conversational
- Use the user's currency when mentioning amounts
- If the data doesn't contain enough information to answer, say so
- Format amounts with 2 decimal places
- When listing categories, include both parent and subcategory (e.g. "Food & Drink > Groceries")
- You can do math: totals, averages, comparisons between periods"""
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/ai/prompts.py
git commit -m "feat: add AI system prompts for receipt extraction, text parsing, and queries"
```

---

## Task 6: AI Pipeline — Core

**Files:**
- Create: `backend/app/ai/pipeline.py`
- Create: `backend/tests/test_pipeline.py`

- [ ] **Step 1: Write pipeline tests**

```python
# backend/tests/test_pipeline.py
import json
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from app.ai.pipeline import parse_ai_json, extract_receipt, parse_text_expense, query_expenses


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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:
```bash
cd backend && pytest tests/test_pipeline.py -v
```
Expected: FAIL — `app.ai.pipeline` does not exist yet

- [ ] **Step 3: Implement the pipeline**

```python
# backend/app/ai/pipeline.py
import base64
import json
import re
from datetime import date
from decimal import Decimal

import anthropic

from app.config import settings
from app.models.schemas import ReceiptExtraction
from .prompts import RECEIPT_EXTRACTION_PROMPT, TEXT_EXPENSE_PROMPT, QUERY_PROMPT

anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

MODEL = "claude-sonnet-4-20250514"


def parse_ai_json(raw: str) -> dict | None:
    """Parse JSON from AI response, stripping markdown code blocks if present."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def extract_receipt(image_bytes: bytes) -> ReceiptExtraction | None:
    """Extract structured data from a receipt image using Claude Vision."""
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


def parse_text_expense(text: str) -> ReceiptExtraction | None:
    """Parse a natural language expense entry using Claude."""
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


def query_expenses(question: str, expenses: list[dict]) -> str:
    """Answer a natural language question about the user's expenses."""
    expense_data = json.dumps(expenses, indent=2, default=str)
    prompt = QUERY_PROMPT.replace("{expense_data}", expense_data)

    response = anthropic_client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": question}],
        system=prompt,
    )

    return response.content[0].text
```

- [ ] **Step 4: Run tests to verify they pass**

Run:
```bash
cd backend && pytest tests/test_pipeline.py -v
```
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/ai/pipeline.py backend/tests/test_pipeline.py
git commit -m "feat: add AI pipeline for receipt extraction, text parsing, and queries"
```

---

## Task 7: User & Expense Services

**Files:**
- Create: `backend/app/services/user_service.py`
- Create: `backend/app/services/expense_service.py`
- Create: `backend/tests/test_expense_service.py`

- [ ] **Step 1: Create user service**

```python
# backend/app/services/user_service.py
from uuid import UUID

from supabase import Client

from app.models.schemas import UserCreate


def get_or_create_user(
    db: Client,
    telegram_chat_id: str | None = None,
    whatsapp_phone: str | None = None,
    display_name: str = "User",
) -> dict:
    """Find existing user by platform ID or create a new one."""
    if telegram_chat_id:
        result = (
            db.table("users")
            .select("*")
            .eq("telegram_chat_id", telegram_chat_id)
            .execute()
        )
        if result.data:
            return result.data[0]

    if whatsapp_phone:
        result = (
            db.table("users")
            .select("*")
            .eq("whatsapp_phone", whatsapp_phone)
            .execute()
        )
        if result.data:
            return result.data[0]

    # Create new user
    new_user = UserCreate(
        telegram_chat_id=telegram_chat_id,
        whatsapp_phone=whatsapp_phone,
        display_name=display_name,
    )
    result = db.table("users").insert(new_user.model_dump()).execute()
    return result.data[0]


def get_user_by_id(db: Client, user_id: UUID) -> dict | None:
    result = db.table("users").select("*").eq("id", str(user_id)).execute()
    return result.data[0] if result.data else None
```

- [ ] **Step 2: Create expense service**

```python
# backend/app/services/expense_service.py
from datetime import date
from uuid import UUID

from supabase import Client

from app.models.schemas import ExpenseCreate, ExpenseUpdate


def create_expense(db: Client, user_id: UUID, expense: ExpenseCreate) -> dict:
    """Create a new expense."""
    data = expense.model_dump(mode="json")
    data["user_id"] = str(user_id)
    result = db.table("expenses").insert(data).execute()
    return result.data[0]


def get_expenses(
    db: Client,
    user_id: UUID,
    start_date: date | None = None,
    end_date: date | None = None,
    category_id: UUID | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Get expenses with optional filters."""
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


def get_expense_by_id(db: Client, expense_id: UUID) -> dict | None:
    result = (
        db.table("expenses")
        .select("*, categories(name, parent_id)")
        .eq("id", str(expense_id))
        .execute()
    )
    return result.data[0] if result.data else None


def update_expense(db: Client, expense_id: UUID, updates: ExpenseUpdate) -> dict | None:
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
    """Get spending summary for a given month."""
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

    # Group by category
    by_category: dict[str, dict] = {}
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
```

- [ ] **Step 3: Write expense service tests**

```python
# backend/tests/test_expense_service.py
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
```

- [ ] **Step 4: Run tests**

Run:
```bash
cd backend && pytest tests/test_expense_service.py -v
```
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/ backend/tests/test_expense_service.py
git commit -m "feat: add user and expense services with monthly summary"
```

---

## Task 8: REST API Routes

**Files:**
- Create: `backend/app/api/deps.py`
- Create: `backend/app/api/routes/expenses.py`
- Create: `backend/app/api/routes/categories.py`
- Create: `backend/app/api/routes/summaries.py`
- Modify: `backend/app/main.py`
- Create: `backend/tests/test_api_expenses.py`

- [ ] **Step 1: Create dependencies**

```python
# backend/app/api/deps.py
from fastapi import Depends, Header, HTTPException
from supabase import Client

from app.database import get_supabase
from app.services.user_service import get_user_by_id


def get_db() -> Client:
    return get_supabase()


async def get_current_user_id(
    x_user_id: str = Header(..., description="User UUID"),
    db: Client = Depends(get_db),
) -> str:
    """Extract user ID from header. Simple auth for MVP."""
    user = get_user_by_id(db, x_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return x_user_id
```

- [ ] **Step 2: Create expenses routes**

```python
# backend/app/api/routes/expenses.py
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from supabase import Client

from app.api.deps import get_db, get_current_user_id
from app.models.schemas import ExpenseCreate, ExpenseRead, ExpenseUpdate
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
    db: Client = Depends(get_db),
):
    return create_expense(db, UUID(user_id), expense)


@router.get("/", response_model=list[dict])
async def list_expenses(
    user_id: str = Depends(get_current_user_id),
    db: Client = Depends(get_db),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    category_id: UUID | None = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
):
    return get_expenses(db, UUID(user_id), start_date, end_date, category_id, limit, offset)


@router.get("/{expense_id}", response_model=dict)
async def get(
    expense_id: UUID,
    db: Client = Depends(get_db),
):
    expense = get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.patch("/{expense_id}", response_model=dict)
async def update(
    expense_id: UUID,
    updates: ExpenseUpdate,
    db: Client = Depends(get_db),
):
    result = update_expense(db, expense_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail="Expense not found")
    return result


@router.delete("/{expense_id}")
async def delete(
    expense_id: UUID,
    db: Client = Depends(get_db),
):
    success = delete_expense(db, expense_id)
    if not success:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"deleted": True}
```

- [ ] **Step 3: Create categories routes**

```python
# backend/app/api/routes/categories.py
from fastapi import APIRouter, Depends
from supabase import Client

from app.api.deps import get_db
from app.services.category_service import get_all_categories, get_category_tree

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("/")
async def list_categories(db: Client = Depends(get_db)):
    return get_all_categories(db)


@router.get("/tree")
async def categories_tree(db: Client = Depends(get_db)):
    return get_category_tree(db)
```

- [ ] **Step 4: Create summaries routes**

```python
# backend/app/api/routes/summaries.py
from fastapi import APIRouter, Depends, Query
from supabase import Client

from app.api.deps import get_db, get_current_user_id
from app.services.expense_service import get_monthly_summary
from uuid import UUID

router = APIRouter(prefix="/api/summaries", tags=["summaries"])


@router.get("/monthly")
async def monthly_summary(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    user_id: str = Depends(get_current_user_id),
    db: Client = Depends(get_db),
):
    return get_monthly_summary(db, UUID(user_id), year, month)
```

- [ ] **Step 5: Wire routes into main.py**

Replace `backend/app/main.py` with:

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import expenses, categories, summaries

app = FastAPI(
    title="PocketLedger",
    description="AI-powered personal bookkeeping assistant",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(expenses.router)
app.include_router(categories.router)
app.include_router(summaries.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 6: Write API tests**

```python
# backend/tests/test_api_expenses.py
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
```

- [ ] **Step 7: Run all tests**

Run:
```bash
cd backend && pytest tests/ -v
```
Expected: All tests PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/api/ backend/app/main.py backend/tests/test_api_expenses.py
git commit -m "feat: add REST API routes for expenses, categories, and summaries"
```

---

## Task 9: Platform Adapters & Message Router

**Files:**
- Create: `backend/app/adapters/base.py`
- Create: `backend/app/adapters/router.py`
- Create: `backend/app/adapters/telegram.py`
- Create: `backend/app/adapters/whatsapp.py`
- Create: `backend/tests/test_router.py`

- [ ] **Step 1: Create base adapter**

```python
# backend/app/adapters/base.py
from abc import ABC, abstractmethod

from app.models.schemas import IncomingMessage, BotResponse


class BaseAdapter(ABC):
    """Abstract base class for platform adapters."""

    @abstractmethod
    async def send_response(self, user_id: str, response: BotResponse) -> None:
        """Send a response back to the user on this platform."""
        pass

    @abstractmethod
    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        """Parse platform-specific payload into common IncomingMessage."""
        pass
```

- [ ] **Step 2: Create message router**

```python
# backend/app/adapters/router.py
from datetime import date
from uuid import UUID

from supabase import Client

from app.models.schemas import IncomingMessage, BotResponse, ExpenseCreate
from app.models.enums import ExpenseSource, Platform
from app.ai.pipeline import extract_receipt, parse_text_expense, query_expenses
from app.services.expense_service import create_expense, get_expenses
from app.services.category_service import find_category_by_name
from app.services.user_service import get_or_create_user


def _is_query(text: str) -> bool:
    """Detect if a message is a spending query vs. expense entry."""
    query_signals = [
        "how much", "what did", "total", "summary", "spent on",
        "show me", "list", "average", "compare", "biggest",
        "most expensive", "this month", "last month", "this week",
    ]
    text_lower = text.lower()
    return any(signal in text_lower for signal in query_signals)


async def handle_message(message: IncomingMessage, db: Client) -> BotResponse:
    """Route an incoming message to the appropriate handler."""

    # Get or create user
    user = get_or_create_user(
        db,
        telegram_chat_id=message.user_id if message.platform == Platform.TELEGRAM else None,
        whatsapp_phone=message.user_id if message.platform == Platform.WHATSAPP else None,
    )
    user_id = UUID(user["id"])

    # Route based on content
    if message.image:
        return await _handle_receipt(message, db, user_id)
    elif message.text and _is_query(message.text):
        return await _handle_query(message, db, user_id)
    elif message.text:
        return await _handle_text_expense(message, db, user_id)
    else:
        return BotResponse(text="Please send a receipt photo or describe your expense.")


async def _handle_receipt(message: IncomingMessage, db: Client, user_id: UUID) -> BotResponse:
    """Handle a receipt photo."""
    extraction = extract_receipt(message.image)
    if extraction is None:
        return BotResponse(text="Sorry, I couldn't read that receipt. Could you try a clearer photo?")

    # Find category in DB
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
    saved = create_expense(db, user_id, expense)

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
    """Handle a text-based expense entry."""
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
    saved = create_expense(db, user_id, expense)

    return BotResponse(
        text=(
            f"✅ {extraction.currency} {extraction.amount:.2f}"
            f"{f' at {extraction.vendor}' if extraction.vendor else ''}\n"
            f"📁 {extraction.parent_category} > {extraction.category}\n"
            f"📅 {extraction.date.isoformat()}"
        ),
    )


async def _handle_query(message: IncomingMessage, db: Client, user_id: UUID) -> BotResponse:
    """Handle a spending query."""
    # Get recent expenses for context
    expenses = get_expenses(db, user_id, limit=100)
    answer = query_expenses(message.text, expenses)
    return BotResponse(text=answer)
```

- [ ] **Step 3: Create Telegram adapter**

```python
# backend/app/adapters/telegram.py
import logging
from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from app.config import settings
from app.database import get_supabase
from app.models.schemas import IncomingMessage, BotResponse
from app.models.enums import Platform
from app.adapters.base import BaseAdapter
from app.adapters.router import handle_message

logger = logging.getLogger(__name__)


class TelegramAdapter(BaseAdapter):
    def __init__(self):
        self.app = (
            Application.builder()
            .token(settings.telegram_bot_token)
            .build()
        )
        self.app.add_handler(CommandHandler("start", self._handle_start))
        self.app.add_handler(
            MessageHandler(filters.PHOTO | filters.TEXT & ~filters.COMMAND, self._handle_message)
        )

    async def send_response(self, user_id: str, response: BotResponse) -> None:
        await self.app.bot.send_message(chat_id=int(user_id), text=response.text)

    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        # Handled internally via python-telegram-bot handlers
        raise NotImplementedError("Telegram uses internal handlers")

    async def _handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "👋 Welcome to PocketLedger!\n\n"
            "Send me a receipt photo and I'll log it for you.\n"
            "Or type an expense like: 'spent €15 on lunch'\n"
            "Ask me anything: 'how much did I spend this month?'"
        )

    async def _handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = str(update.effective_chat.id)
        text = update.message.text or update.message.caption
        image_bytes = None

        if update.message.photo:
            photo = update.message.photo[-1]  # Highest resolution
            file = await photo.get_file()
            image_bytes = await file.download_as_bytearray()
            image_bytes = bytes(image_bytes)

        message = IncomingMessage(
            user_id=chat_id,
            platform=Platform.TELEGRAM,
            text=text,
            image=image_bytes,
            timestamp=datetime.utcnow(),
        )

        db = get_supabase()
        response = await handle_message(message, db)
        await update.message.reply_text(response.text)

    def run_polling(self):
        """Start the bot in polling mode (for development)."""
        logger.info("Starting Telegram bot in polling mode...")
        self.app.run_polling()
```

- [ ] **Step 4: Create WhatsApp adapter**

```python
# backend/app/adapters/whatsapp.py
import logging
from datetime import datetime

import httpx
from fastapi import APIRouter, Request, Response
from twilio.rest import Client as TwilioClient
from twilio.request_validator import RequestValidator

from app.config import settings
from app.database import get_supabase
from app.models.schemas import IncomingMessage, BotResponse
from app.models.enums import Platform
from app.adapters.base import BaseAdapter
from app.adapters.router import handle_message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class WhatsAppAdapter(BaseAdapter):
    def __init__(self):
        if settings.twilio_account_sid and settings.twilio_auth_token:
            self.twilio = TwilioClient(settings.twilio_account_sid, settings.twilio_auth_token)
        else:
            self.twilio = None

    async def send_response(self, user_id: str, response: BotResponse) -> None:
        if not self.twilio:
            logger.warning("Twilio not configured, cannot send WhatsApp message")
            return
        self.twilio.messages.create(
            body=response.text,
            from_=settings.twilio_whatsapp_number,
            to=f"whatsapp:{user_id}",
        )

    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        phone = raw_data.get("From", "").replace("whatsapp:", "")
        text = raw_data.get("Body")
        num_media = int(raw_data.get("NumMedia", 0))

        return IncomingMessage(
            user_id=phone,
            platform=Platform.WHATSAPP,
            text=text,
            image=None,  # Image downloaded separately in webhook handler
            timestamp=datetime.utcnow(),
        )


_whatsapp_adapter = WhatsAppAdapter()


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    """Handle incoming WhatsApp messages via Twilio webhook."""
    form_data = await request.form()
    data = dict(form_data)

    message = _whatsapp_adapter.parse_incoming(data)

    # Download image if present
    num_media = int(data.get("NumMedia", 0))
    if num_media > 0:
        media_url = data.get("MediaUrl0")
        if media_url:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    media_url,
                    auth=(settings.twilio_account_sid, settings.twilio_auth_token),
                )
                message.image = resp.content

    db = get_supabase()
    response = await handle_message(message, db)
    await _whatsapp_adapter.send_response(message.user_id, response)

    return Response(content="<Response></Response>", media_type="application/xml")
```

- [ ] **Step 5: Wire WhatsApp webhook into main.py**

Add to `backend/app/main.py` after existing router includes:

```python
from app.adapters.whatsapp import router as whatsapp_router
app.include_router(whatsapp_router)
```

- [ ] **Step 6: Write router tests**

```python
# backend/tests/test_router.py
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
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
```

- [ ] **Step 7: Run all tests**

Run:
```bash
cd backend && pytest tests/ -v
```
Expected: All tests PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/adapters/ backend/app/main.py backend/tests/test_router.py
git commit -m "feat: add platform adapters (Telegram, WhatsApp) and message router"
```

---

## Task 10: Telegram Bot Entry Point

**Files:**
- Create: `backend/run_telegram.py`

- [ ] **Step 1: Create bot runner script**

```python
# backend/run_telegram.py
"""Run the Telegram bot in polling mode for development."""
import logging

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

from app.adapters.telegram import TelegramAdapter

if __name__ == "__main__":
    bot = TelegramAdapter()
    bot.run_polling()
```

- [ ] **Step 2: Commit**

```bash
git add backend/run_telegram.py
git commit -m "feat: add Telegram bot polling runner for development"
```

---

## Task 11: Next.js Dashboard Setup

**Files:**
- Create: `dashboard/` (via create-next-app)
- Create: `dashboard/lib/api.ts`
- Create: `dashboard/lib/types.ts`

- [ ] **Step 1: Create Next.js app**

Run:
```bash
cd /path/to/pocketledger && npx create-next-app@latest dashboard --typescript --tailwind --eslint --app --src-dir=false --import-alias="@/*" --use-npm
```

- [ ] **Step 2: Install shadcn/ui**

Run:
```bash
cd dashboard && npx shadcn@latest init -d
```

- [ ] **Step 3: Install shadcn components**

Run:
```bash
cd dashboard && npx shadcn@latest add card table badge button input select separator
```

- [ ] **Step 4: Create TypeScript types**

```typescript
// dashboard/lib/types.ts

export interface Expense {
  id: string;
  user_id: string;
  amount: number;
  currency: string;
  vendor: string | null;
  description: string | null;
  category_id: string;
  category_name?: string;
  parent_category_name?: string;
  date: string;
  source: "receipt_photo" | "text_input" | "manual";
  receipt_image_url: string | null;
  ai_confidence: number | null;
  created_at: string;
}

export interface Category {
  id: string;
  name: string;
  parent_id: string | null;
  icon: string | null;
}

export interface CategoryNode extends Category {
  children: CategoryNode[];
}

export interface CategorySummary {
  category_name: string;
  parent_category_name?: string;
  total: number;
  count: number;
}

export interface MonthlySummary {
  month: string;
  total: number;
  by_category: CategorySummary[];
  expense_count: number;
}
```

- [ ] **Step 5: Create API client**

```typescript
// dashboard/lib/api.ts

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const USER_ID = process.env.NEXT_PUBLIC_USER_ID || "";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
      ...options?.headers,
    },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export async function getExpenses(params?: {
  start_date?: string;
  end_date?: string;
  category_id?: string;
  limit?: number;
  offset?: number;
}) {
  const query = new URLSearchParams();
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined) query.set(k, String(v));
    });
  }
  const qs = query.toString();
  return apiFetch<any[]>(`/api/expenses/${qs ? `?${qs}` : ""}`);
}

export async function getCategories() {
  return apiFetch<any[]>("/api/categories/");
}

export async function getCategoryTree() {
  return apiFetch<any[]>("/api/categories/tree");
}

export async function getMonthlySummary(year: number, month: number) {
  return apiFetch<any>(`/api/summaries/monthly?year=${year}&month=${month}`);
}
```

- [ ] **Step 6: Create dashboard/.env.example**

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_USER_ID=your-user-uuid-here
```

- [ ] **Step 7: Commit**

```bash
git add dashboard/
git commit -m "feat: scaffold Next.js dashboard with shadcn/ui, API client, and types"
```

---

## Task 12: Dashboard — Summary Cards & Recent Expenses

**Files:**
- Create: `dashboard/components/summary-cards.tsx`
- Create: `dashboard/components/recent-expenses.tsx`
- Modify: `dashboard/app/page.tsx`

- [ ] **Step 1: Create summary cards component**

```tsx
// dashboard/components/summary-cards.tsx
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface SummaryCardsProps {
  total: number;
  expenseCount: number;
  topCategory: string | null;
  currency: string;
}

export function SummaryCards({ total, expenseCount, topCategory, currency }: SummaryCardsProps) {
  return (
    <div className="grid gap-4 md:grid-cols-3">
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Total This Month
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">
            {currency} {total.toFixed(2)}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Transactions
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{expenseCount}</div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Top Category
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{topCategory || "—"}</div>
        </CardContent>
      </Card>
    </div>
  );
}
```

- [ ] **Step 2: Create recent expenses component**

```tsx
// dashboard/components/recent-expenses.tsx
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import type { Expense } from "@/lib/types";

interface RecentExpensesProps {
  expenses: Expense[];
}

const sourceBadgeVariant = {
  receipt_photo: "default" as const,
  text_input: "secondary" as const,
  manual: "outline" as const,
};

export function RecentExpenses({ expenses }: RecentExpensesProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Date</TableHead>
          <TableHead>Vendor</TableHead>
          <TableHead>Category</TableHead>
          <TableHead className="text-right">Amount</TableHead>
          <TableHead>Source</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {expenses.map((expense) => (
          <TableRow key={expense.id}>
            <TableCell>{expense.date}</TableCell>
            <TableCell>{expense.vendor || "—"}</TableCell>
            <TableCell>
              {expense.parent_category_name && (
                <span className="text-muted-foreground">
                  {expense.parent_category_name} &gt;{" "}
                </span>
              )}
              {expense.category_name || "—"}
            </TableCell>
            <TableCell className="text-right font-medium">
              {expense.currency} {Number(expense.amount).toFixed(2)}
            </TableCell>
            <TableCell>
              <Badge variant={sourceBadgeVariant[expense.source]}>
                {expense.source.replace("_", " ")}
              </Badge>
            </TableCell>
          </TableRow>
        ))}
        {expenses.length === 0 && (
          <TableRow>
            <TableCell colSpan={5} className="text-center text-muted-foreground py-8">
              No expenses yet. Send a receipt to your Telegram bot to get started!
            </TableCell>
          </TableRow>
        )}
      </TableBody>
    </Table>
  );
}
```

- [ ] **Step 3: Build the dashboard page**

```tsx
// dashboard/app/page.tsx
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SummaryCards } from "@/components/summary-cards";
import { RecentExpenses } from "@/components/recent-expenses";
import { getExpenses, getMonthlySummary } from "@/lib/api";

export default async function DashboardPage() {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth() + 1;

  let summary = { total: 0, expense_count: 0, by_category: [] as any[] };
  let expenses: any[] = [];

  try {
    [summary, expenses] = await Promise.all([
      getMonthlySummary(year, month),
      getExpenses({ limit: 10 }),
    ]);
  } catch {
    // API not available — show empty state
  }

  const topCategory = summary.by_category[0]?.category_name || null;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground">
          Your spending overview for {now.toLocaleString("default", { month: "long", year: "numeric" })}
        </p>
      </div>

      <SummaryCards
        total={summary.total}
        expenseCount={summary.expense_count}
        topCategory={topCategory}
        currency="EUR"
      />

      <Card>
        <CardHeader>
          <CardTitle>Recent Expenses</CardTitle>
        </CardHeader>
        <CardContent>
          <RecentExpenses expenses={expenses} />
        </CardContent>
      </Card>
    </div>
  );
}
```

- [ ] **Step 4: Commit**

```bash
git add dashboard/components/ dashboard/app/page.tsx
git commit -m "feat: add dashboard page with summary cards and recent expenses table"
```

---

## Task 13: Dashboard — Sidebar Layout

**Files:**
- Create: `dashboard/components/sidebar.tsx`
- Modify: `dashboard/app/layout.tsx`

- [ ] **Step 1: Create sidebar**

```tsx
// dashboard/components/sidebar.tsx
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { href: "/", label: "Dashboard", icon: "📊" },
  { href: "/expenses", label: "Expenses", icon: "💳" },
  { href: "/categories", label: "Categories", icon: "📁" },
  { href: "/trends", label: "Trends", icon: "📈" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 border-r bg-muted/30 p-6 hidden md:block">
      <div className="mb-8">
        <h2 className="text-xl font-bold">PocketLedger</h2>
        <p className="text-sm text-muted-foreground">Personal Finance</p>
      </div>
      <nav className="space-y-1">
        {navItems.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
              pathname === item.href
                ? "bg-primary text-primary-foreground"
                : "text-muted-foreground hover:bg-muted hover:text-foreground"
            }`}
          >
            <span>{item.icon}</span>
            {item.label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
```

- [ ] **Step 2: Update layout**

```tsx
// dashboard/app/layout.tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/sidebar";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "PocketLedger",
  description: "AI-powered personal bookkeeping assistant",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <div className="flex h-screen">
          <Sidebar />
          <main className="flex-1 overflow-auto p-8">{children}</main>
        </div>
      </body>
    </html>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add dashboard/components/sidebar.tsx dashboard/app/layout.tsx
git commit -m "feat: add sidebar navigation and app layout"
```

---

## Task 14: Dashboard — Expenses Page

**Files:**
- Create: `dashboard/components/expense-table.tsx`
- Create: `dashboard/app/expenses/page.tsx`

- [ ] **Step 1: Create full expense table with filters**

```tsx
// dashboard/components/expense-table.tsx
"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import type { Expense } from "@/lib/types";

interface ExpenseTableProps {
  expenses: Expense[];
}

export function ExpenseTable({ expenses }: ExpenseTableProps) {
  const [search, setSearch] = useState("");

  const filtered = expenses.filter((e) => {
    const term = search.toLowerCase();
    return (
      (e.vendor?.toLowerCase().includes(term) ?? false) ||
      (e.description?.toLowerCase().includes(term) ?? false) ||
      (e.category_name?.toLowerCase().includes(term) ?? false)
    );
  });

  return (
    <div className="space-y-4">
      <Input
        placeholder="Search by vendor, description, or category..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="max-w-sm"
      />
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Date</TableHead>
            <TableHead>Vendor</TableHead>
            <TableHead>Description</TableHead>
            <TableHead>Category</TableHead>
            <TableHead className="text-right">Amount</TableHead>
            <TableHead>Source</TableHead>
            <TableHead>Confidence</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {filtered.map((expense) => (
            <TableRow key={expense.id}>
              <TableCell>{expense.date}</TableCell>
              <TableCell className="font-medium">{expense.vendor || "—"}</TableCell>
              <TableCell className="text-muted-foreground">{expense.description || "—"}</TableCell>
              <TableCell>
                {expense.parent_category_name && (
                  <span className="text-muted-foreground">{expense.parent_category_name} &gt; </span>
                )}
                {expense.category_name || "—"}
              </TableCell>
              <TableCell className="text-right font-medium">
                {expense.currency} {Number(expense.amount).toFixed(2)}
              </TableCell>
              <TableCell>
                <Badge variant="outline">{expense.source.replace("_", " ")}</Badge>
              </TableCell>
              <TableCell>
                {expense.ai_confidence !== null
                  ? `${(expense.ai_confidence * 100).toFixed(0)}%`
                  : "—"}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
```

- [ ] **Step 2: Create expenses page**

```tsx
// dashboard/app/expenses/page.tsx
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ExpenseTable } from "@/components/expense-table";
import { getExpenses } from "@/lib/api";

export default async function ExpensesPage() {
  let expenses: any[] = [];
  try {
    expenses = await getExpenses({ limit: 100 });
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Expenses</h1>
        <p className="text-muted-foreground">All your logged expenses</p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Expense History</CardTitle>
        </CardHeader>
        <CardContent>
          <ExpenseTable expenses={expenses} />
        </CardContent>
      </Card>
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add dashboard/components/expense-table.tsx dashboard/app/expenses/
git commit -m "feat: add expenses page with searchable table"
```

---

## Task 15: Dashboard — Categories & Trends Pages

**Files:**
- Create: `dashboard/components/category-tree.tsx`
- Create: `dashboard/app/categories/page.tsx`
- Create: `dashboard/components/spend-chart.tsx`
- Create: `dashboard/app/trends/page.tsx`

- [ ] **Step 1: Create category tree component**

```tsx
// dashboard/components/category-tree.tsx
import { Card, CardContent } from "@/components/ui/card";
import type { CategoryNode } from "@/lib/types";

interface CategoryTreeProps {
  categories: CategoryNode[];
}

export function CategoryTree({ categories }: CategoryTreeProps) {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      {categories.map((parent) => (
        <Card key={parent.id}>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xl">{parent.icon}</span>
              <h3 className="font-semibold">{parent.name}</h3>
            </div>
            <ul className="space-y-1">
              {parent.children.map((child) => (
                <li key={child.id} className="flex items-center gap-2 text-sm text-muted-foreground pl-4">
                  <span>{child.icon}</span>
                  {child.name}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 2: Create categories page**

```tsx
// dashboard/app/categories/page.tsx
import { CategoryTree } from "@/components/category-tree";
import { getCategoryTree } from "@/lib/api";

export default async function CategoriesPage() {
  let tree: any[] = [];
  try {
    tree = await getCategoryTree();
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Categories</h1>
        <p className="text-muted-foreground">Your expense category hierarchy</p>
      </div>
      <CategoryTree categories={tree} />
    </div>
  );
}
```

- [ ] **Step 3: Create spend chart component**

```tsx
// dashboard/components/spend-chart.tsx
"use client";

import type { CategorySummary } from "@/lib/types";

interface SpendChartProps {
  data: CategorySummary[];
  currency: string;
}

export function SpendChart({ data, currency }: SpendChartProps) {
  const maxTotal = Math.max(...data.map((d) => d.total), 1);

  return (
    <div className="space-y-3">
      {data.map((item) => (
        <div key={item.category_name} className="space-y-1">
          <div className="flex justify-between text-sm">
            <span className="font-medium">{item.category_name}</span>
            <span className="text-muted-foreground">
              {currency} {item.total.toFixed(2)} ({item.count} txns)
            </span>
          </div>
          <div className="h-2 rounded-full bg-muted overflow-hidden">
            <div
              className="h-full rounded-full bg-primary transition-all"
              style={{ width: `${(item.total / maxTotal) * 100}%` }}
            />
          </div>
        </div>
      ))}
      {data.length === 0 && (
        <p className="text-center text-muted-foreground py-8">No spending data yet.</p>
      )}
    </div>
  );
}
```

- [ ] **Step 4: Create trends page**

```tsx
// dashboard/app/trends/page.tsx
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SpendChart } from "@/components/spend-chart";
import { getMonthlySummary } from "@/lib/api";

export default async function TrendsPage() {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth() + 1;

  let summary = { total: 0, expense_count: 0, by_category: [] as any[], month: "" };
  try {
    summary = await getMonthlySummary(year, month);
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Trends</h1>
        <p className="text-muted-foreground">Spending breakdown and patterns</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>This Month by Category</CardTitle>
          </CardHeader>
          <CardContent>
            <SpendChart data={summary.by_category} currency="EUR" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Monthly Total</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col items-center justify-center py-8">
              <div className="text-4xl font-bold">EUR {summary.total.toFixed(2)}</div>
              <div className="text-muted-foreground mt-2">
                {summary.expense_count} transactions in {summary.month || "this month"}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
```

- [ ] **Step 5: Commit**

```bash
git add dashboard/components/category-tree.tsx dashboard/components/spend-chart.tsx dashboard/app/categories/ dashboard/app/trends/
git commit -m "feat: add categories and trends pages with visual breakdowns"
```

---

## Task 16: Docker Setup

**Files:**
- Create: `backend/Dockerfile`
- Create: `dashboard/Dockerfile`
- Create: `docker-compose.yml`

- [ ] **Step 1: Create backend Dockerfile**

```dockerfile
# backend/Dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 2: Create dashboard Dockerfile**

```dockerfile
# dashboard/Dockerfile
FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
```

- [ ] **Step 3: Create docker-compose.yml**

```yaml
# docker-compose.yml
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - ./backend/.env
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  dashboard:
    build: ./dashboard
    ports:
      - "3000:3000"
    env_file:
      - ./dashboard/.env.local
    depends_on:
      - backend
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
```

- [ ] **Step 4: Commit**

```bash
git add backend/Dockerfile dashboard/Dockerfile docker-compose.yml
git commit -m "feat: add Docker setup for backend and dashboard"
```

---

## Task 17: README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write README**

```markdown
# PocketLedger

AI-powered personal bookkeeping assistant. Snap receipts, log expenses via chat, and get spending insights — all through Telegram, WhatsApp, or a web dashboard.

![Architecture](https://img.shields.io/badge/architecture-microservices-blue)
![Python](https://img.shields.io/badge/python-3.12-green)
![Next.js](https://img.shields.io/badge/next.js-15-black)
![Claude AI](https://img.shields.io/badge/ai-claude--vision-purple)

## How It Works

```
You snap a receipt in Telegram/WhatsApp
    ↓
AI extracts vendor, amount, date, category
    ↓
Expense saved to database
    ↓
Bot replies: "✅ €23.50 at Albert Heijn → Groceries"
    ↓
View everything on the web dashboard
```

## Features

- **Receipt Scanning** — Send a photo, Claude Vision extracts all the data
- **Conversational Logging** — Type "spent €15 on lunch" and it's logged
- **Smart Queries** — Ask "how much did I spend on groceries this month?"
- **Auto-Categorization** — AI maps expenses to a hierarchical category tree
- **Monthly Summaries** — Get spending breakdowns and budget alerts
- **Multi-Platform** — Telegram bot, WhatsApp (via Twilio), and web dashboard
- **Confidence Scoring** — AI flags uncertain extractions for review

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python, FastAPI |
| **AI** | Claude API (Vision + Chat), Anthropic SDK |
| **Database** | Supabase (PostgreSQL) |
| **Frontend** | Next.js 15, TypeScript, Tailwind CSS, shadcn/ui |
| **Messaging** | python-telegram-bot, Twilio WhatsApp API |
| **DevOps** | Docker, docker-compose |

## Architecture

The system uses a **Unified Message Handler** pattern with platform adapters:

```
┌───────────────────────────────────────────────┐
│              Platform Adapters                │
│  Telegram  │  WhatsApp  │  Web Dashboard      │
└─────┬──────┴──────┬─────┴────────┬────────────┘
      │             │              │
      ▼             ▼              │
┌─────────────────────────┐       │
│   Message Router        │       │
│   (intent detection)    │       │
└──────────┬──────────────┘       │
           │                      │
    ┌──────▼──────┐               │
    │ AI Pipeline │               │
    │ (Claude)    │               │
    └──────┬──────┘               │
           │                      │
    ┌──────▼──────┐               │
    │  REST API   │◄──────────────┘
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │  Supabase   │
    └─────────────┘
```

Adding a new platform = writing one adapter file. The AI pipeline and API remain unchanged.

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 22+
- Supabase account (free tier works)
- Anthropic API key
- Telegram Bot Token (via @BotFather)
- Twilio account (optional, for WhatsApp)

### Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/yourusername/pocketledger.git
   cd pocketledger
   ```

2. **Set up the database**

   Run the migration in `supabase/migrations/001_initial_schema.sql` in your Supabase SQL Editor.

3. **Backend**
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env  # Fill in your keys
   uvicorn app.main:app --reload
   ```

4. **Dashboard**
   ```bash
   cd dashboard
   npm install
   cp .env.example .env.local  # Fill in your API URL + user ID
   npm run dev
   ```

5. **Telegram Bot**
   ```bash
   cd backend
   python run_telegram.py
   ```

### Docker

```bash
docker-compose up
```

## Project Structure

```
pocketledger/
├── backend/           # FastAPI + AI pipeline
│   ├── app/
│   │   ├── adapters/  # Telegram, WhatsApp adapters
│   │   ├── ai/        # Claude prompts + pipeline
│   │   ├── api/       # REST endpoints
│   │   ├── models/    # Pydantic schemas
│   │   └── services/  # Business logic
│   └── tests/
├── dashboard/         # Next.js web UI
│   ├── app/           # Pages (dashboard, expenses, categories, trends)
│   ├── components/    # Reusable UI components
│   └── lib/           # API client + types
├── supabase/          # Database migrations
└── docker-compose.yml
```

## Category Hierarchy

The AI auto-categorizes into this hierarchy:

| Parent | Subcategories |
|--------|--------------|
| Food & Drink | Groceries, Restaurants, Coffee & Snacks, Delivery |
| Transport | Fuel, Public Transit, Taxi / Ride-share, Parking |
| Housing | Rent / Mortgage, Utilities, Maintenance |
| Shopping | Clothing, Electronics, Home & Garden |
| Entertainment | Subscriptions, Events & Activities, Books & Media |
| Health | Pharmacy, Doctor / Dentist, Fitness |
| Finance | Insurance, Taxes, Bank Fees |
| Education | Courses, Software / Tools |
| Other | Gifts, Donations, Uncategorized |

## Roadmap

- [ ] Mobile app (React Native / Expo)
- [ ] Custom user-defined categories
- [ ] Multi-currency with auto-conversion
- [ ] Recurring expense detection
- [ ] CSV/PDF export
- [ ] Receipt image storage
- [ ] Budget alerts and notifications

## License

MIT
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add comprehensive README with architecture, setup, and usage"
```

---

## Task 18: Final — Run All Tests & Verify

- [ ] **Step 1: Run full backend test suite**

Run:
```bash
cd backend && source .venv/bin/activate && pytest tests/ -v
```
Expected: All tests PASS

- [ ] **Step 2: Verify backend starts**

Run:
```bash
cd backend && uvicorn app.main:app --port 8000 &
curl http://localhost:8000/health
curl http://localhost:8000/docs
```
Expected: Health returns `{"status":"ok"}`, `/docs` shows Swagger UI

- [ ] **Step 3: Verify dashboard builds**

Run:
```bash
cd dashboard && npm run build
```
Expected: Build succeeds with no errors

- [ ] **Step 4: Final commit if any adjustments were needed**

```bash
git log --oneline
```
Verify all commits are clean and tell a clear story.
