"""Run the Telegram bot in polling mode for development."""
import logging

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

from app.adapters.telegram import TelegramAdapter

if __name__ == "__main__":
    bot = TelegramAdapter()
    bot.run_polling()
