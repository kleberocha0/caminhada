"""Orquestração da conversa — entrega resposta para webhook handler."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.integrations import openai_client
from app.core.logging import get_logger
from app.core.models import User
from app.luana import intents
from app.luana.knowledge import FAQ, SYSTEM_PROMPT
from app.luana.models import Conversation, Message

logger = get_logger("luana")
HISTORY_LIMIT = 20


async def upsert_user(session: AsyncSession, *, channel: str, external_id: str) -> User:
    stmt = (
        select(User).where(User.phone == external_id)
        if channel == "whatsapp"
        else select(User).where(User.instagram_id == external_id)
    )
    user = (await session.execute(stmt)).scalar_one_or_none()
    if user:
        return user
    user = User(
        phone=external_id if channel == "whatsapp" else None,
        instagram_id=external_id if channel == "instagram" else None,
    )
    session.add(user)
    await session.flush()
    return user


async def get_or_create_conversation(session: AsyncSession, user: User, channel: str) -> Conversation:
    stmt = (
        select(Conversation)
        .where(Conversation.user_id == user.id, Conversation.channel == channel)
        .order_by(Conversation.last_at.desc())
        .limit(1)
    )
    conv = (await session.execute(stmt)).scalar_one_or_none()
    if conv:
        return conv
    conv = Conversation(user_id=user.id, channel=channel)
    session.add(conv)
    await session.flush()
    return conv


async def _history(session: AsyncSession, conv_id: int) -> list[dict]:
    stmt = (
        select(Message)
        .where(Message.conversation_id == conv_id)
        .order_by(Message.created_at.desc())
        .limit(HISTORY_LIMIT)
    )
    rows = list((await session.execute(stmt)).scalars())
    rows.reverse()
    return [{"role": m.role, "content": m.content} for m in rows]


async def handle_incoming(session: AsyncSession, *, channel: str, external_id: str, text: str) -> str:
    """Recebe mensagem do usuário, devolve a resposta a enviar."""
    user = await upsert_user(session, channel=channel, external_id=external_id)
    conv = await get_or_create_conversation(session, user, channel)

    session.add(Message(conversation_id=conv.id, role="user", content=text))

    intent = intents.classify(text)
    reply: str

    if intent in FAQ:
        reply = FAQ[intent]
    elif settings.openai_api_key:
        history = await _history(session, conv.id)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history, {"role": "user", "content": text}]
        try:
            reply = await openai_client.chat(messages)
        except Exception:
            logger.exception("openai_failed", extra={"event": "luana.openai_failed"})
            reply = "No momento estou com dificuldade para responder. Tente novamente em instantes."
    else:
        reply = (
            "Olá! Aqui é a Luana 🌕 da Caminhada Noturna da Lua Cheia. "
            "Posso te ajudar com datas, inscrição, local, valores e kit do evento."
        )

    session.add(Message(conversation_id=conv.id, role="assistant", content=reply))
    await session.commit()
    return reply
