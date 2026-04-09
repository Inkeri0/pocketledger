from typing import Optional
from uuid import UUID
from supabase import Client


def get_all_categories(db: Client) -> list:
    result = db.table("categories").select("*").execute()
    return result.data


def get_category_tree(db: Client) -> list:
    all_cats = get_all_categories(db)
    parents = [c for c in all_cats if c["parent_id"] is None]
    tree = []
    for parent in parents:
        children = [c for c in all_cats if c["parent_id"] == parent["id"]]
        tree.append({**parent, "children": children})
    return tree


def find_category_by_name(db: Client, name: str) -> Optional[dict]:
    result = db.table("categories").select("*").eq("name", name).execute()
    return result.data[0] if result.data else None


def get_category_with_parent(db: Client, category_id: UUID) -> Optional[dict]:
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
