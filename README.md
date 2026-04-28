# Caminhada Noturna da Lua Cheia

Monorepo das soluções digitais do evento **Caminhada Noturna da Lua Cheia**:

- **Luana** — chatbot oficial (WhatsApp + Instagram, via Meta Cloud API).
- **Loja** — catálogo e venda de camisetas e produtos do evento.

> Arquitetura completa em [docs/arquitetura.md](docs/arquitetura.md).

## Estrutura

```
.
├── backend/            # FastAPI (módulos: core, luana, store, webhooks)
├── infra/              # docker-compose, Caddyfile, scripts de deploy
├── docs/               # arquitetura, contexto, decisões
└── README.md
```

A loja web (frontend) e o app mobile virão como pastas próprias (`store-web/`, `app-mobile/`) quando entrarem no roadmap — ambos consomem a mesma API.

## Subir o backend localmente

Pré-requisitos: Docker Desktop.

```powershell
cd infra
copy .env.example .env       # ajuste os segredos
docker compose up --build
```

API em http://localhost:8000 — docs interativas em http://localhost:8000/docs.

## Roadmap resumido

Veja [docs/arquitetura.md](docs/arquitetura.md#8-roadmap-consolidado).
