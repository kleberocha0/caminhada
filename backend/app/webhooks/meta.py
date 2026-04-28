"""Webhook Meta — verificação + recepção (WhatsApp e Instagram)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_session
from app.core.integrations.meta import MetaClient
from app.core.logging import get_logger
from app.core.rate_limit import allow
from app.core.security import verify_meta_signature
from app.luana import service as luana_service

logger = get_logger("webhook.meta")
router = APIRouter()


@router.get("")
async def verify(
    hub_mode: str = Query(alias="hub.mode"),
    hub_challenge: str = Query(alias="hub.challenge"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
) -> int:
    if hub_mode != "subscribe" or hub_verify_token != settings.meta_verify_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="invalid_verify_token")
    return int(hub_challenge)


@router.post("")
async def receive(request: Request, session: AsyncSession = Depends(get_session)) -> dict:
    raw = await request.body()
    signature = request.headers.get("x-hub-signature-256")
    if settings.meta_app_secret and not verify_meta_signature(settings.meta_app_secret, raw, signature):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="bad_signature")

    payload = await request.json()
    meta_client = MetaClient()

    for entry in payload.get("entry", []):
        # WhatsApp
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for message in value.get("messages", []) or []:
                from_number = message.get("from")
                text = (message.get("text") or {}).get("body", "")
                if not from_number or not text:
                    continue
                if not await allow(f"wa:{from_number}", limit=20, window_seconds=60):
                    logger.warning("rate_limited", extra={"channel": "whatsapp", "user_id": from_number})
                    continue
                reply = await luana_service.handle_incoming(
                    session, channel="whatsapp", external_id=from_number, text=text
                )
                await meta_client.send_whatsapp_text(from_number, reply)

        # Instagram
        for messaging in entry.get("messaging", []) or []:
            sender = (messaging.get("sender") or {}).get("id")
            text = (messaging.get("message") or {}).get("text", "")
            if not sender or not text:
                continue
            if not await allow(f"ig:{sender}", limit=20, window_seconds=60):
                continue
            reply = await luana_service.handle_incoming(
                session, channel="instagram", external_id=sender, text=text
            )
            await meta_client.send_instagram_text(sender, reply)

    return {"received": True}
