"""Conhecimento estático da Luana — Fase 1 (FAQ)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class EventInfo:
    name: str = "Caminhada Noturna da Lua Cheia"
    site: str = "https://caminhadanoturna.com"
    instagram: str = "@caminhadanoturna"
    whatsapp: str = "+55 61 98104-3219"


SYSTEM_PROMPT = """Você é a Luana, assistente oficial da Caminhada Noturna da Lua Cheia.
Responda em português, com tom acolhedor, breve e direto. Sempre confirme datas no site oficial
(https://caminhadanoturna.com) e jamais invente preços, horários ou locais.
Se a pergunta envolver saúde, ofereça orientações gerais e sempre recomende avaliação profissional.
Se o usuário pedir para comprar produtos, encaminhe para o catálogo e gere o link de pagamento."""


FAQ: dict[str, str] = {
    "datas": "Confira as próximas datas em https://caminhadanoturna.com/agenda.",
    "inscricao": "Inscrições abrem 30 dias antes de cada caminhada no nosso site.",
    "local": "O ponto de encontro é divulgado por aqui e no site na semana do evento.",
    "valores": "Os valores variam por edição — consulte sempre a página oficial da próxima caminhada.",
    "kit": "Cada inscrição inclui camiseta, número de peito e kit lanche. Camisetas extras à venda na loja.",
}
