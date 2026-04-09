from fastapi import Depends, Header, HTTPException
from supabase import Client

from app.database import get_supabase
from app.services.user_service import get_user_by_id


def get_db(db: Client = Depends(get_supabase)) -> Client:
    return db


async def get_current_user_id(
    x_user_id: str = Header(..., description="User UUID"),
    db: Client = Depends(get_supabase),
) -> str:
    user = get_user_by_id(db, x_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return x_user_id
