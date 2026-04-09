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
