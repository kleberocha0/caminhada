"""Casos de uso da loja (catálogo + checkout)."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import DomainError, NotFound
from app.core.integrations.mercado_pago import MercadoPagoClient
from app.store.models import Order, OrderItem, Product
from app.store.schemas import CheckoutIn, CheckoutOut


async def list_products(session: AsyncSession) -> list[Product]:
    rows = await session.execute(select(Product).where(Product.active.is_(True)).order_by(Product.name))
    return list(rows.scalars())


async def create_checkout(session: AsyncSession, payload: CheckoutIn) -> CheckoutOut:
    product_ids = [i.product_id for i in payload.items]
    rows = await session.execute(select(Product).where(Product.id.in_(product_ids)))
    products = {p.id: p for p in rows.scalars()}

    if len(products) != len(set(product_ids)):
        raise NotFound("Produto não encontrado", code="product_not_found")

    items_payload: list[dict] = []
    total = 0
    order = Order(external_reference=str(uuid.uuid4()))
    session.add(order)
    await session.flush()

    for item in payload.items:
        product = products[item.product_id]
        if not product.active:
            raise DomainError(f"Produto {product.sku} indisponível", code="product_inactive")
        if product.stock < item.quantity:
            raise DomainError(f"Estoque insuficiente para {product.sku}", code="out_of_stock")
        line_total = product.price_cents * item.quantity
        total += line_total
        session.add(OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price_cents=product.price_cents,
        ))
        items_payload.append({
            "id": str(product.id),
            "title": product.name,
            "quantity": item.quantity,
            "currency_id": "BRL",
            "unit_price": round(product.price_cents / 100, 2),
        })

    order.total_cents = total

    if not settings.mercado_pago_access_token:
        # Modo dev/teste sem Mercado Pago: devolve URL fake
        await session.commit()
        return CheckoutOut(
            order_id=order.id,
            payment_url=f"https://example.invalid/pay/{order.external_reference}",
            external_reference=order.external_reference or "",
        )

    mp = MercadoPagoClient()
    pref = await mp.create_preference(
        items=items_payload,
        external_reference=order.external_reference or "",
        back_urls={
            "success": "https://caminhadanoturna.com/loja/obrigado",
            "failure": "https://caminhadanoturna.com/loja/erro",
            "pending": "https://caminhadanoturna.com/loja/pendente",
        },
    )
    await session.commit()
    return CheckoutOut(
        order_id=order.id,
        payment_url=pref.get("init_point") or pref.get("sandbox_init_point", ""),
        external_reference=order.external_reference or "",
    )
