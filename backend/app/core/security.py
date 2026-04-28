"""Utilitários de segurança: HMAC Meta + JWT da loja."""
import hashlib
import hmac
from datetime import datetime, timedelta, timezone

from jose import jwt

from app.core.config import settings

JWT_ALGORITHM = "HS256"
JWT_EXPIRES_MIN = 60 * 24


def verify_meta_signature(app_secret: str, payload: bytes, header_signature: str | None) -> bool:
    """Valida X-Hub-Signature-256 enviado pela Meta."""
    if not header_signature or not app_secret:
        return False
    try:
        algo, received = header_signature.split("=", 1)
    except ValueError:
        return False
    if algo != "sha256":
        return False
    expected = hmac.new(app_secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received)


def create_access_token(subject: str, extra: dict | None = None) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=JWT_EXPIRES_MIN)).timestamp()),
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[JWT_ALGORITHM])
