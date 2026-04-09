from typing import Optional
from uuid import UUID

from supabase import Client

from app.models.schemas import UserCreate


def get_or_create_user(
    db: Client,
    telegram_chat_id: Optional[str] = None,
    whatsapp_phone: Optional[str] = None,
    display_name: str = "User",
) -> dict:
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

    new_user = UserCreate(
        telegram_chat_id=telegram_chat_id,
        whatsapp_phone=whatsapp_phone,
        display_name=display_name,
    )
    result = db.table("users").insert(new_user.model_dump()).execute()
    return result.data[0]


def get_user_by_id(db: Client, user_id) -> Optional[dict]:
    result = db.table("users").select("*").eq("id", str(user_id)).execute()
    return result.data[0] if result.data else None
