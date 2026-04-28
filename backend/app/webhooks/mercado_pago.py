"""Webhook Mercado Pago — atualiza status do pedido."""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.integrations.mercado_pago import MercadoPagoClient
from app.core.logging import get_logger
from app.store.models import Order, Payment

logger = get_logger("webhook.mp")
router = APIRouter()


@router.post("")
async def receive(request: Request, session: AsyncSession = Depends(get_session)) -> dict:
    body = await request.json()
    if body.get("type") != "payment":
        return {"ignored": True}

    payment_id = str((body.get("data") or {}).get("id") or "")
    if not payment_id:
        return {"ignored": True}

    mp = MercadoPagoClient()
    detail = await mp.get_payment(payment_id)
    external_ref = detail.get("external_reference")
    status_str = detail.get("status", "pending")

    order = (
        await session.execute(select(Order).where(Order.external_reference == external_ref))
    ).scalar_one_or_none()
    if not order:
        logger.warning("order not found for mp payment", extra={"event": "mp.order_missing"})
        return {"ignored": True}

    payment = Payment(
        order_id=order.id,
        provider="mercado_pago",
        provider_payment_id=payment_id,
        status=status_str,
        amount_cents=int(round(float(detail.get("transaction_amount", 0)) * 100)),
        raw_payload=json.dumps(detail, ensure_ascii=False)[:8000],
    )
    session.add(payment)

    if status_str == "approved":
        order.status = "paid"
    elif status_str in {"cancelled", "rejected"}:
        order.status = "cancelled"
    elif status_str == "refunded":
        order.status = "refunded"

    await session.commit()
    return {"ok": True}
