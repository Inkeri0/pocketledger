import logging
from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from app.config import settings
from app.database import get_supabase
from app.models.schemas import IncomingMessage, BotResponse
from app.models.enums import Platform
from app.adapters.base import BaseAdapter
from app.adapters.router import handle_message

logger = logging.getLogger(__name__)


class TelegramAdapter(BaseAdapter):
    def __init__(self):
        self.app = (
            Application.builder()
            .token(settings.telegram_bot_token)
            .build()
        )
        self.app.add_handler(CommandHandler("start", self._handle_start))
        self.app.add_handler(
            MessageHandler(filters.PHOTO | filters.TEXT & ~filters.COMMAND, self._handle_message)
        )

    async def send_response(self, user_id: str, response: BotResponse) -> None:
        await self.app.bot.send_message(chat_id=int(user_id), text=response.text)

    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        raise NotImplementedError("Telegram uses internal handlers")

    async def _handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "👋 Welcome to PocketLedger!\n\n"
            "Send me a receipt photo and I'll log it for you.\n"
            "Or type an expense like: 'spent €15 on lunch'\n"
            "Ask me anything: 'how much did I spend this month?'"
        )

    async def _handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = str(update.effective_chat.id)
        text = update.message.text or update.message.caption
        image_bytes = None

        if update.message.photo:
            photo = update.message.photo[-1]
            file = await photo.get_file()
            image_bytes = await file.download_as_bytearray()
            image_bytes = bytes(image_bytes)

        message = IncomingMessage(
            user_id=chat_id,
            platform=Platform.TELEGRAM,
            text=text,
            image=image_bytes,
            timestamp=datetime.utcnow(),
        )

        db = get_supabase()
        response = await handle_message(message, db)
        await update.message.reply_text(response.text)

    def run_polling(self):
        logger.info("Starting Telegram bot in polling mode...")
        self.app.run_polling()
