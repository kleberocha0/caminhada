"""Rotas da loja (catálogo público + checkout)."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import DomainError, to_http
from app.store import service
from app.store.schemas import CheckoutIn, CheckoutOut, ProductOut

router = APIRouter()


@router.get("/products", response_model=list[ProductOut])
async def list_products(session: AsyncSession = Depends(get_session)) -> list[ProductOut]:
    products = await service.list_products(session)
    return [ProductOut.model_validate(p) for p in products]


@router.post("/checkout", response_model=CheckoutOut)
async def checkout(payload: CheckoutIn, session: AsyncSession = Depends(get_session)) -> CheckoutOut:
    try:
        return await service.create_checkout(session, payload)
    except DomainError as exc:
        raise to_http(exc) from exc
