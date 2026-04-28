# Contribuindo

## Fluxo

1. Crie uma branch a partir de `main`: `feat/<nome>` ou `fix/<nome>`.
2. Commits no padrão **Conventional Commits**: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`.
3. Abra Pull Request — o CI precisa passar (`ruff` + `pytest`).
4. Pelo menos uma revisão antes de merge em `main`.
5. Merge em `main` que toque `backend/` ou `infra/` dispara deploy automático.

## Padrões de código

- Python 3.12, formatação e lint com **Ruff** (`ruff check . && ruff format .`).
- Tipagem em todos os contratos públicos (funções, schemas Pydantic).
- Sem comentários óbvios; documentar apenas o "porquê".
- Testes para regras de negócio em `backend/tests/`.

## Decisões de arquitetura

Mudanças estruturais devem ser registradas como **ADR** em [docs/adr/](docs/adr/).
Use o template existente.

## Segredos

Nunca commite `.env`, tokens, chaves. Use o `.env.example` como referência.
