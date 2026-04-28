"""Cliente Mercado Pago (criação de preferências de checkout)."""
from __future__ import annotations

import httpx

from app.core.config import settings

MP_API = "https://api.mercadopago.com"


class MercadoPagoClient:
    def __init__(self, access_token: str | None = None) -> None:
        self.access_token = access_token or settings.mercado_pago_access_token

    async def create_preference(self, items: list[dict], external_reference: str, back_urls: dict) -> dict:
        payload = {
            "items": items,
            "external_reference": external_reference,
            "back_urls": back_urls,
            "auto_return": "approved",
        }
        headers = {"Authorization": f"Bearer {self.access_token}"}
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{MP_API}/checkout/preferences", json=payload, headers=headers)
            r.raise_for_status()
            return r.json()

    async def get_payment(self, payment_id: str) -> dict:
        headers = {"Authorization": f"Bearer {self.access_token}"}
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(f"{MP_API}/v1/payments/{payment_id}", headers=headers)
            r.raise_for_status()
            return r.json()
