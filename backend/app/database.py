# backend/app/database.py
from typing import Optional

from supabase import create_client, Client

from .config import settings

_client: Optional[Client] = None


def get_supabase() -> Client:
    global _client
    if _client is None:
        _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client
