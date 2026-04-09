import logging
from datetime import datetime

import httpx
from fastapi import APIRouter, Request, Response
from twilio.rest import Client as TwilioClient

from app.config import settings
from app.database import get_supabase
from app.models.schemas import IncomingMessage, BotResponse
from app.models.enums import Platform
from app.adapters.base import BaseAdapter
from app.adapters.router import handle_message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class WhatsAppAdapter(BaseAdapter):
    def __init__(self):
        if settings.twilio_account_sid and settings.twilio_auth_token:
            self.twilio = TwilioClient(settings.twilio_account_sid, settings.twilio_auth_token)
        else:
            self.twilio = None

    async def send_response(self, user_id: str, response: BotResponse) -> None:
        if not self.twilio:
            logger.warning("Twilio not configured, cannot send WhatsApp message")
            return
        self.twilio.messages.create(
            body=response.text,
            from_=settings.twilio_whatsapp_number,
            to=f"whatsapp:{user_id}",
        )

    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        phone = raw_data.get("From", "").replace("whatsapp:", "")
        text = raw_data.get("Body")

        return IncomingMessage(
            user_id=phone,
            platform=Platform.WHATSAPP,
            text=text,
            image=None,
            timestamp=datetime.utcnow(),
        )


_whatsapp_adapter = WhatsAppAdapter()


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    form_data = await request.form()
    data = dict(form_data)

    message = _whatsapp_adapter.parse_incoming(data)

    num_media = int(data.get("NumMedia", 0))
    if num_media > 0:
        media_url = data.get("MediaUrl0")
        if media_url:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    media_url,
                    auth=(settings.twilio_account_sid, settings.twilio_auth_token),
                )
                message.image = resp.content

    db = get_supabase()
    response = await handle_message(message, db)
    await _whatsapp_adapter.send_response(message.user_id, response)

    return Response(content="<Response></Response>", media_type="application/xml")
