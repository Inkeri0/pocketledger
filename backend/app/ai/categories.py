from typing import Optional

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

ALL_SUBCATEGORIES: list[str] = [
    sub for subs in CATEGORY_TREE.values() for sub in subs
]


def get_parent_category(subcategory: str) -> Optional[str]:
    for parent, children in CATEGORY_TREE.items():
        if subcategory in children:
            return parent
    return None


def format_category_tree_for_prompt() -> str:
    lines = []
    for parent, children in CATEGORY_TREE.items():
        lines.append(f"{parent}")
        for child in children:
            lines.append(f"  - {child}")
    return "\n".join(lines)
