# PocketLedger

AI-powered personal bookkeeping assistant. Snap receipts, log expenses via chat, and get spending insights — all through Telegram, WhatsApp, or a web dashboard.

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
