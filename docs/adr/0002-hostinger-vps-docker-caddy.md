# 0002 — Hospedagem em VPS Hostinger com Docker + Caddy

- **Status**: aceita
- **Data**: 2026-04-23

## Contexto

O domínio `caminhadanoturna.com` já está no Hostinger. Plano atual aparenta ser Shared (só PHP). Precisamos de webhooks HTTPS, Python, Postgres e Redis.

## Decisão

Contratar **VPS KVM Hostinger** (1 vCPU / 4 GB inicialmente). Toda a stack roda em **Docker Compose** (api, db, redis, caddy). **Caddy** termina TLS e obtém certificados Let's Encrypt automaticamente. Subdomínio `api.caminhadanoturna.com` aponta para o VPS.

A loja web (frontend estático) pode continuar no Shared atual ou ser servida via Next.js no VPS.

## Consequências

- **Positivas**: controle total, custo previsível (~R$30–50/mês), HTTPS sem trabalho manual, mesmo painel/conta do domínio.
- **Negativas**: responsabilidade de patch de SO (mitigado por `unattended-upgrades`); precisa de backup próprio.
- **Revisão**: migrar para Cloud Run/Render se o tráfego crescer significativamente.

## Alternativas consideradas

- Render / Railway: mais simples, mas custo cresce rápido e não consolida tudo no mesmo provedor do domínio.
- Hostinger Cloud: caro para o estágio inicial.
