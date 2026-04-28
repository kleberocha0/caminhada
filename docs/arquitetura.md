# Arquitetura — Caminhada Noturna da Lua Cheia

Documento de arquitetura unificada que cobre as duas soluções planejadas:

1. **Luana** — chatbot do evento (WhatsApp + Instagram, via Meta Cloud API)
2. **Loja** — venda de camisetas e produtos (web hoje, app + venda via chat depois)

Tudo é projetado como um único backend modular para evitar reescrita entre fases.

---

## 1. Princípios

- **Monorepo modular**: um backend FastAPI com módulos independentes (`luana`, `store`, `core`). Permite deploy único no VPS hoje e split em microserviços depois sem refatoração de domínio.
- **Domain-driven**: cada módulo tem seu próprio `models`, `services`, `schemas`, `routers`.
- **Camada `core` compartilhada**: usuário, autenticação, configuração, banco, integrações externas (Meta, OpenAI, Mercado Pago).
- **API-first**: tanto a loja web quanto a Luana e o futuro app consomem a mesma API REST.
- **Webhooks isolados**: endpoints Meta/Mercado Pago separados em `app/webhooks/` para facilitar verificação de assinatura e logs.

---

## 2. Visão geral

```
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│  Instagram DM    │   │  WhatsApp        │   │  Loja Web /      │
│                  │   │  Business        │   │  App Mobile      │
└────────┬─────────┘   └────────┬─────────┘   └────────┬─────────┘
         │ Meta Cloud API       │                      │ HTTPS
         └──────────┬───────────┘                      │
                    ▼                                  ▼
             ┌─────────────────────────────────────────────┐
             │            FastAPI Backend (VPS)            │
             │  ┌────────┐ ┌────────┐ ┌────────┐ ┌──────┐  │
             │  │webhooks│ │ luana  │ │ store  │ │ core │  │
             │  └───┬────┘ └───┬────┘ └───┬────┘ └──┬───┘  │
             │      └──────────┼──────────┘         │      │
             │                 ▼                    ▼      │
             │           PostgreSQL          Redis (cache/ │
             │                                 sessões)    │
             └─────────────────────────────────────────────┘
                    │                │                │
                    ▼                ▼                ▼
              OpenAI API     Mercado Pago      Meta Graph API
```

---

## 3. Módulos

### 3.1 `core`
Compartilhado por todos os módulos.
- `config.py` — `pydantic-settings`, lê `.env`.
- `db.py` — engine SQLAlchemy + sessão assíncrona.
- `models/user.py` — usuário unificado (telefone, ig_id, email, consentimentos LGPD).
- `security.py` — JWT para a loja, verificação de assinatura HMAC dos webhooks Meta.
- `integrations/` — clients para Meta, OpenAI, Mercado Pago.

### 3.2 `luana` (chatbot)
- **Fase 1 (ManyChat)**: backend ainda não é obrigatório. ManyChat trata os fluxos de FAQ. Mesmo assim já cadastramos o webhook Meta apontando para nosso backend, em paralelo, para começarmos a coletar leads.
- **Fase 2 (própria)**:
  - `routers/whatsapp.py`, `routers/instagram.py` — recebem webhook Meta.
  - `services/conversation.py` — orquestra contexto + chamada ao OpenAI.
  - `services/intents.py` — classifica intenção (informação do evento, saúde, compra).
  - `models/conversation.py` — histórico por usuário.
- **Fase 3 (vendas)**:
  - `services/checkout.py` — gera link de pagamento via `store` + envia pelo chat.
  - usa `store.services.catalog` (mesmo backend, sem chamada HTTP).

### 3.3 `store`
- `models/product.py`, `models/order.py`, `models/payment.py`.
- `routers/catalog.py` — público (loja web).
- `routers/checkout.py` — cria pedido + link Mercado Pago.
- `routers/admin.py` — CRUD protegido por JWT.
- `webhooks/mercado_pago.py` — confirma pagamento.

### 3.4 `webhooks`
- `meta.py` — verificação (`GET` com `hub.challenge`) e recebimento (`POST`).
- `mercado_pago.py`.

---

## 4. Banco de dados

PostgreSQL único, schemas separados por contexto:
- `core.users`, `core.consents`
- `luana.conversations`, `luana.messages`
- `store.products`, `store.orders`, `store.order_items`, `store.payments`

Migrations com **Alembic** desde o início.

---

## 5. Frontend

| Superfície     | Tecnologia recomendada                               | Fase |
|----------------|------------------------------------------------------|------|
| Loja web       | Next.js 14 (App Router) ou simples HTML estático servido pelo Hostinger Shared atual, consumindo API do VPS | 1–2 |
| Painel admin   | Mesma app Next.js, rota `/admin` protegida           | 2 |
| App mobile     | React Native (Expo) reutilizando a mesma API         | 4+ |

A primeira entrega da loja pode ser servida estaticamente em `caminhadanoturna.com` (Hostinger Shared) apontando para a API em `api.caminhadanoturna.com` (VPS).

---

## 6. Infraestrutura

- **Domínio principal**: `caminhadanoturna.com` (já existente, Hostinger).
- **API**: subdomínio `api.caminhadanoturna.com` apontando para o VPS.
- **VPS Hostinger KVM 1** (1 vCPU / 4 GB) — suficiente para fases 1–2.
- **Stack no VPS**:
  - Docker + docker-compose
  - Containers: `api` (FastAPI/uvicorn), `db` (Postgres 16), `redis`, `caddy` (reverse proxy + HTTPS automático).
- **CI/CD**: GitHub Actions → SSH deploy (`docker compose pull && up -d`).
- **Observabilidade**: logs JSON em stdout + `loki`/`grafana` opcional na fase 2.

---

## 7. Segurança e LGPD

- HTTPS obrigatório (Caddy automatiza Let's Encrypt).
- Verificação HMAC SHA-256 de todo webhook Meta (`X-Hub-Signature-256`).
- Segredos só em `.env` no VPS (nunca no git). `.env.example` versionado.
- Consentimento LGPD registrado por usuário antes de enviar mensagens não-transacionais.
- Dados de saúde (Fase 2) são sensíveis: armazenamento criptografado a nível de coluna (`pgcrypto`) e retenção mínima.

---

## 8. Roadmap consolidado

| Fase | Entrega                                                  | Stack ativa |
|------|-----------------------------------------------------------|-------------|
| 0    | Repo, arquitetura, scaffolding backend, infra base        | FastAPI + Docker |
| 1    | Luana FAQ via ManyChat + Meta Business + número ativo     | ManyChat |
| 1.b  | Loja web MVP (catálogo + checkout Mercado Pago)           | FastAPI + frontend simples |
| 2    | Luana própria (FastAPI + OpenAI), substitui ManyChat aos poucos | + OpenAI + Postgres |
| 3    | Vendas via chat (Luana → catálogo → pagamento)            | integração interna |
| 4    | App mobile (Expo) + recursos de saúde personalizados      | React Native |

---

## 9. Próximas ações operacionais (fora do código)

1. Verificar plano Hostinger e contratar VPS KVM se necessário.
2. Criar Meta Business Account em `business.facebook.com`.
3. Vincular o número **61 98104-3219** ao WhatsApp Business API.
4. Criar conta Mercado Pago (ou PagSeguro) e gerar credenciais sandbox.
5. Criar conta OpenAI e gerar API key (apenas Fase 2).
