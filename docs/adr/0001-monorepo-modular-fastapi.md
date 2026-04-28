# 0001 — Monorepo modular FastAPI

- **Status**: aceita
- **Data**: 2026-04-23

## Contexto

Precisamos atender duas frentes (Luana e Loja) que vão evoluir em paralelo, com possível extração futura para microserviços. Equipe pequena, deploy único barato no início.

## Decisão

Adotar **monorepo** com um backend FastAPI dividido em módulos de domínio (`core`, `luana`, `store`, `webhooks`). Cada módulo tem `models`, `schemas`, `service`, `router`. Banco PostgreSQL único compartilhado, mas com prefixos de tabela por domínio (`luana_*`, `store_*`).

## Consequências

- **Positivas**: deploy e operação simples; reuso direto de `core`; sem latência inter-serviços; refator entre módulos é trivial.
- **Negativas**: acoplamento de release (subir tudo junto); ao crescer, será necessário extrair módulos.
- **Revisão**: reavaliar quando algum módulo precisar escalar de forma muito diferente do outro.

## Alternativas consideradas

- Microserviços desde o início — complexidade desnecessária para o estágio atual.
- Backends separados por solução — duplicaria `core` (usuário, integrações, segurança).
