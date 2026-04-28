"""Classificador simples de intenção (Fase 1, sem ML)."""
from __future__ import annotations

KEYWORDS: dict[str, tuple[str, ...]] = {
    "datas": ("data", "datas", "quando", "próxima", "proxima", "agenda"),
    "inscricao": ("inscri", "inscrever", "vaga"),
    "local": ("local", "onde", "ponto de encontro", "endere"),
    "valores": ("valor", "preço", "preco", "quanto custa", "custa"),
    "kit": ("kit", "camiseta", "número", "numero", "lanche"),
    "saude": ("saúde", "saude", "treino", "alongamento", "lesão", "lesao", "preparação", "preparacao"),
    "comprar": ("comprar", "loja", "camiseta a venda", "produto"),
}


def classify(text: str) -> str:
    t = text.lower()
    for intent, kws in KEYWORDS.items():
        if any(k in t for k in kws):
            return intent
    return "outro"
