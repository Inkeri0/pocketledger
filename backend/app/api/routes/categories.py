from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase
from app.services.category_service import get_all_categories, get_category_tree

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("/")
async def list_categories(db: Client = Depends(get_supabase)):
    return get_all_categories(db)


@router.get("/tree")
async def categories_tree(db: Client = Depends(get_supabase)):
    return get_category_tree(db)
