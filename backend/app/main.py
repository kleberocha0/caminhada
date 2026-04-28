"""Composição da aplicação FastAPI."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.db import init_db
from app.core.logging import setup_logging
from app.core.middleware import RequestContextMiddleware
from app.luana.router import router as luana_router
from app.store.router import router as store_router
from app.webhooks.router import router as webhooks_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_logging("INFO" if settings.env != "dev" else "DEBUG")
    await init_db()
    yield


app = FastAPI(
    title="Caminhada Noturna API",
    version="0.1.0",
    description="Backend unificado: Luana (chatbot) + Loja.",
    lifespan=lifespan,
    docs_url="/docs" if settings.env != "prod" else None,
    redoc_url=None,
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok", "env": settings.env}


app.include_router(webhooks_router, prefix="/webhooks", tags=["webhooks"])
app.include_router(luana_router, prefix="/luana", tags=["luana"])
app.include_router(store_router, prefix="/store", tags=["store"])
