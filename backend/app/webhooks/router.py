"""Agrupador de webhooks externos."""
from fastapi import APIRouter

from app.webhooks.mercado_pago import router as mp_router
from app.webhooks.meta import router as meta_router

router = APIRouter()
router.include_router(meta_router, prefix="/meta")
router.include_router(mp_router, prefix="/mercado-pago")
