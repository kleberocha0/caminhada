"""Acesso ao banco com SQLAlchemy assíncrono."""
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def init_db() -> None:
    """Cria tabelas em dev. Em produção, use Alembic."""
    if settings.env != "dev":
        return
    # Importa modelos para registrar no metadata
    from app.core import models as _core_models  # noqa: F401
    from app.luana import models as _luana_models  # noqa: F401
    from app.store import models as _store_models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
