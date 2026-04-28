"""Rotas administrativas/diagnóstico da Luana (não recebe webhook — isso é em /webhooks)."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.luana.models import Conversation, Message

router = APIRouter()


@router.get("/stats")
async def stats(session: AsyncSession = Depends(get_session)) -> dict:
    convs = (await session.execute(select(func.count(Conversation.id)))).scalar_one()
    msgs = (await session.execute(select(func.count(Message.id)))).scalar_one()
    return {"conversations": convs, "messages": msgs}
