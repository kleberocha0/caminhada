"""Rate limiting simples baseado em Redis (token bucket por chave)."""
from __future__ import annotations

import time

import redis.asyncio as redis_asyncio

from app.core.config import settings

_redis: redis_asyncio.Redis | None = None


async def get_redis() -> redis_asyncio.Redis:
    global _redis
    if _redis is None:
        _redis = redis_asyncio.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def allow(key: str, limit: int, window_seconds: int) -> bool:
    """Janela deslizante simplificada. Retorna False quando estoura o limite."""
    r = await get_redis()
    now = int(time.time())
    bucket = f"rl:{key}:{now // window_seconds}"
    pipe = r.pipeline()
    pipe.incr(bucket, 1)
    pipe.expire(bucket, window_seconds + 1)
    count, _ = await pipe.execute()
    return int(count) <= limit
