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
