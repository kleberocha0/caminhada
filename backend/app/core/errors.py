"""Exceções de domínio reutilizáveis."""
from fastapi import HTTPException, status


class DomainError(Exception):
    """Erro de regra de negócio (mapeado para 422 por padrão)."""

    status_code: int = status.HTTP_422_UNPROCESSABLE_ENTITY

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or self.__class__.__name__


class NotFound(DomainError):
    status_code = status.HTTP_404_NOT_FOUND


class Unauthorized(DomainError):
    status_code = status.HTTP_401_UNAUTHORIZED


class Forbidden(DomainError):
    status_code = status.HTTP_403_FORBIDDEN


def to_http(exc: DomainError) -> HTTPException:
    return HTTPException(
        status_code=exc.status_code,
        detail={"code": exc.code, "message": exc.message},
    )
