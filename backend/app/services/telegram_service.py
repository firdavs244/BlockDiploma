"""Telegram notification service using Bot API."""

import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

_TELEGRAM_API = "https://api.telegram.org"


class TelegramService:
    """Sends notifications to a Telegram chat via Bot API."""

    def __init__(self) -> None:
        self._token = settings.TELEGRAM_BOT_TOKEN
        self._chat_id = settings.TELEGRAM_CHAT_ID
        self._enabled = bool(self._token and self._chat_id)

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def send_message(self, text: str) -> None:
        """Send a message to the configured Telegram chat."""
        if not self._enabled:
            logger.debug("Telegram not configured, skipping notification")
            return
        url = f"{_TELEGRAM_API}/bot{self._token}/sendMessage"
        payload = {
            "chat_id": self._chat_id,
            "text": text,
            "parse_mode": "HTML",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code != 200:
                    logger.warning("Telegram API error: %s", resp.text)
        except Exception:
            logger.exception("Failed to send Telegram notification")

    async def notify_diploma_issued(
        self, diploma_number: str, student_name: str, university_name: str
    ) -> None:
        text = (
            f"<b>Yangi diplom chiqarildi</b>\n\n"
            f"Diplom: <code>{diploma_number}</code>\n"
            f"Talaba: {student_name}\n"
            f"Universitet: {university_name}"
        )
        await self.send_message(text)

    async def notify_diploma_revoked(
        self, diploma_number: str, student_name: str, reason: str
    ) -> None:
        text = (
            f"<b>Diplom bekor qilindi</b>\n\n"
            f"Diplom: <code>{diploma_number}</code>\n"
            f"Talaba: {student_name}\n"
            f"Sabab: {reason}"
        )
        await self.send_message(text)

    async def notify_university_registered(
        self, university_name: str, code: str
    ) -> None:
        text = (
            f"<b>Yangi universitet ro'yxatdan o'tdi</b>\n\n"
            f"Nomi: {university_name}\n"
            f"Kodi: <code>{code}</code>"
        )
        await self.send_message(text)
