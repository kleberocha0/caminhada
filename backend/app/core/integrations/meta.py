"""Cliente fino para a Meta Cloud API (WhatsApp + Instagram)."""
from __future__ import annotations

import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("meta")
META_GRAPH = "https://graph.facebook.com/v20.0"


class MetaClient:
    def __init__(self, access_token: str | None = None, phone_number_id: str | None = None) -> None:
        self.access_token = access_token or settings.meta_access_token
        self.phone_number_id = phone_number_id or settings.meta_phone_number_id

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    async def send_whatsapp_text(self, to: str, body: str) -> dict:
        url = f"{META_GRAPH}/{self.phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"preview_url": False, "body": body},
        }
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(url, json=payload, headers=self._headers)
            if r.status_code >= 400:
                logger.error(
                    "whatsapp send failed: %s", r.text,
                    extra={"event": "meta.send_failed", "channel": "whatsapp"},
                )
            r.raise_for_status()
            return r.json()

    async def send_instagram_text(self, ig_user_id: str, body: str) -> dict:
        url = f"{META_GRAPH}/me/messages"
        payload = {"recipient": {"id": ig_user_id}, "message": {"text": body}}
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(url, json=payload, headers=self._headers)
            r.raise_for_status()
            return r.json()
