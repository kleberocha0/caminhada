# Backend — Caminhada Noturna da Lua Cheia

FastAPI modular que serve a **Luana** (chatbot) e a **Loja**.

## Módulos

```
app/
├── core/         # config, db, segurança, integrações compartilhadas
├── luana/        # chatbot (conversa, intents, OpenAI)
├── store/        # catálogo, pedidos, pagamentos
├── webhooks/     # endpoints externos (Meta, Mercado Pago)
└── main.py       # composição da aplicação FastAPI
```

## Dev local (sem Docker)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
copy ..\infra\.env.example .env
uvicorn app.main:app --reload
```

## Migrations

```powershell
alembic revision --autogenerate -m "mensagem"
alembic upgrade head
```
