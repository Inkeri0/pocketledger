# PocketLedger — Design Specification

**Date:** 2026-04-09
**Status:** Approved
**Purpose:** Portfolio project — AI-powered personal bookkeeping assistant

---

## 1. Overview

PocketLedger is an AI-powered personal bookkeeping assistant. Users interact via Telegram, WhatsApp, or a web dashboard to:

- Snap receipt photos for automatic data extraction
- Log expenses conversationally ("spent €15 on lunch")
- Query spending ("how much on groceries this month?")
- Receive monthly summaries, weekly digests, and budget alerts

The project uses a **Unified Message Handler** architecture with an adapter pattern, ensuring all platforms share one AI pipeline and one REST API.

## 2. Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| AI | Claude API (vision + chat), Anthropic SDK |
| Database | Supabase (Postgres) |
| Frontend | Next.js (App Router), TypeScript, Tailwind, shadcn/ui |
| Telegram | python-telegram-bot |
| WhatsApp | Twilio WhatsApp API |
| DevOps | Docker, docker-compose |
| Future | React Native / Expo mobile app |

## 3. Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Clients                           │
│  Telegram Bot  │  WhatsApp (Twilio)  │  Web Dashboard│
└──────┬─────────┴──────────┬──────────┴───────┬──────┘
       │                    │                  │
       ▼                    ▼                  │
┌─────────────────────────────────┐            │
│  FastAPI Backend                │            │
│  ┌───────────┐  ┌────────────┐ │            │
│  │ Platform   │  │ Message    │ │            │
│  │ Adapters   │→ │ Router     │ │            │
│  └───────────┘  └─────┬──────┘ │            │
│                       │        │            │
│              ┌────────▼──────┐ │            │
│              │  AI Pipeline  │ │            │
│              │  (Claude API) │ │            │
│              └────────┬──────┘ │            │
│                       │        │            │
│              ┌────────▼──────┐ │            │
│              │  REST API     │◄├────────────┘
│              └────────┬──────┘ │
└───────────────────────┼────────┘
                        │
               ┌────────▼──────┐
               │   Supabase    │
               │  (Postgres)   │
               └───────────────┘
```

### Core Components

**Platform Adapters** — Thin per-platform layer. Normalizes incoming messages (text, image, or both) into a common `IncomingMessage` schema. Adding a new platform = one new adapter file.

**Message Router** — Determines user intent: receipt photo, manual expense, spending query, or command. Routes to the appropriate handler.

**AI Pipeline (Claude API)** — Three modes:
1. Receipt extraction (Claude Vision) — parses vendor, amount, date, category, currency, VAT
2. Conversational logging — parses natural language expense entries
3. Query & insights — answers spending questions using expense data as context

**REST API** — Standard CRUD for expenses, categories, summaries. Serves the web dashboard and future mobile app.

**Supabase** — Postgres for all data: expenses, categories, user preferences.

**Next.js Dashboard** — Web UI for charts, trends, expense management.

## 4. Data Model

### users
| Column | Type | Notes |
|--------|------|-------|
| id | uuid, PK | |
| telegram_chat_id | text, nullable | |
| whatsapp_phone | text, nullable | |
| display_name | text | |
| currency | text | Default 'EUR' |
| created_at | timestamp | |

### categories
| Column | Type | Notes |
|--------|------|-------|
| id | uuid, PK | |
| name | text | e.g. "Groceries" |
| parent_id | uuid, FK → categories | e.g. parent = "Food" |
| icon | text, nullable | |

### expenses
| Column | Type | Notes |
|--------|------|-------|
| id | uuid, PK | |
| user_id | uuid, FK → users | |
| amount | decimal | |
| currency | text | |
| vendor | text, nullable | |
| description | text, nullable | |
| category_id | uuid, FK → categories | |
| date | date | Receipt date, not insertion date |
| source | enum | 'receipt_photo', 'text_input', 'manual' |
| receipt_image_url | text, nullable | |
| ai_confidence | float, nullable | How confident the AI was in extraction |
| raw_ai_response | jsonb, nullable | Full extraction for debugging |
| created_at | timestamp | |

### budgets (future, schema-ready)
| Column | Type | Notes |
|--------|------|-------|
| id | uuid, PK | |
| user_id | uuid, FK → users | |
| category_id | uuid, FK → categories | |
| monthly_limit | decimal | |
| currency | text | |

## 5. AI Pipeline Detail

### Receipt Extraction (Claude Vision)
- User sends photo → Claude analyzes with structured extraction prompt
- Returns: `{ vendor, amount, date, category, currency, vat, confidence }`
- AI maps to closest category in the predefined hierarchy
- Low-confidence extractions flagged in bot reply

### Conversational Expense Logging
- User types "spent €15 on lunch at Wagamama"
- Claude parses intent, amount, vendor, category from natural language
- Same structured output as receipt extraction

### Query & Insights
- Natural language queries answered using user's expense data as context
- Budget alerts: after each expense, check if category crosses 80%/100% of budget limit

### Prompt Strategy
- One system prompt per mode, all returning structured JSON (except queries → natural language)
- System prompt includes the full category tree so Claude maps to valid categories

## 6. Message Schema

```python
# What every adapter produces
IncomingMessage:
    user_id: str            # platform-specific ID
    platform: "telegram" | "whatsapp"
    text: str | None
    image: bytes | None
    timestamp: datetime

# What the AI pipeline returns
BotResponse:
    text: str               # Human-readable reply
    expense: Expense | None # Parsed expense if applicable
```

## 7. Platform Adapters

### Telegram
- Library: `python-telegram-bot`
- Polling mode for dev, webhook for production
- Handles: text, photo, photo + caption

### WhatsApp
- Service: Twilio WhatsApp API
- Webhook endpoint receives incoming messages
- Same normalization to `IncomingMessage`

## 8. Web Dashboard (Next.js)

### Pages
- **Dashboard** — Total spend this month, top categories pie chart, recent expenses
- **Expenses** — Filterable/searchable table, click for details + receipt image
- **Categories** — Category tree view, spend per category
- **Trends** — Monthly spending over time, category comparisons

### Stack
- Next.js App Router with Server Components
- Fetches from FastAPI REST API
- Tailwind CSS + shadcn/ui

## 9. Project Structure

```
pocketledger/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── adapters/
│   │   │   ├── base.py          # Abstract adapter
│   │   │   ├── telegram.py
│   │   │   └── whatsapp.py
│   │   ├── ai/
│   │   │   ├── pipeline.py      # Main AI orchestrator
│   │   │   ├── prompts.py       # System prompts per mode
│   │   │   └── categories.py    # Category tree definition
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── expenses.py
│   │   │   │   ├── categories.py
│   │   │   │   └── summaries.py
│   │   │   └── deps.py          # Dependencies (DB, auth)
│   │   ├── models/              # Pydantic + DB models
│   │   ├── services/            # Business logic
│   │   └── config.py
│   ├── requirements.txt
│   └── Dockerfile
├── dashboard/
│   ├── app/                     # Next.js App Router
│   │   ├── page.tsx             # Dashboard overview
│   │   ├── expenses/
│   │   ├── categories/
│   │   └── trends/
│   ├── components/
│   ├── package.json
│   └── Dockerfile
├── README.md
└── docker-compose.yml           # Local dev: backend + dashboard
```

## 10. Category Hierarchy (Initial)

```
Food & Drink
├── Groceries
├── Restaurants
├── Coffee & Snacks
├── Delivery

Transport
├── Fuel
├── Public Transit
├── Taxi / Ride-share
├── Parking

Housing
├── Rent / Mortgage
├── Utilities
├── Maintenance

Shopping
├── Clothing
├── Electronics
├── Home & Garden

Entertainment
├── Subscriptions
├── Events & Activities
├── Books & Media

Health
├── Pharmacy
├── Doctor / Dentist
├── Fitness

Finance
├── Insurance
├── Taxes
├── Bank Fees

Education
├── Courses
├── Software / Tools

Other
├── Gifts
├── Donations
├── Uncategorized
```

## 11. Future / Phase 2

- Mobile app (React Native / Expo) — talks to same REST API
- User-defined custom categories
- Multi-currency with auto-conversion
- Recurring expense detection
- CSV/PDF export
- Google Sheets sync (optional)
- Receipt image storage (Supabase Storage)
