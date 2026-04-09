from enum import Enum


class ExpenseSource(str, Enum):
    RECEIPT_PHOTO = "receipt_photo"
    TEXT_INPUT = "text_input"
    MANUAL = "manual"


class Platform(str, Enum):
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    WEB = "web"
