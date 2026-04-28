# Política de Segurança

## Reportando vulnerabilidades

Envie um e-mail para **security@caminhadanoturna.com** com:

- Descrição do problema e impacto.
- Passos para reproduzir.
- Versão / commit afetado.

Compromisso: resposta inicial em até 72h, correção priorizada conforme severidade (CVSS).

## Práticas obrigatórias do projeto

- HTTPS sempre — Caddy gerencia certificados Let's Encrypt.
- Verificação HMAC SHA-256 (`X-Hub-Signature-256`) em todo webhook Meta.
- Segredos somente em `.env` no servidor; nunca commitar.
- Dependências escaneadas por Dependabot (GitHub) — atualizações de segurança aplicadas em até 7 dias.
- Containers rodam como usuário `app` não-root.
- Banco e Redis em rede `internal` Docker, sem exposição externa.
- Firewall (UFW) abre apenas 22, 80 e 443.
- `fail2ban` ativo para SSH.
- Logs estruturados em JSON, sem dados sensíveis (telefone/email mascarados em logs de erro).

## OWASP Top 10 — checklist

| Risco | Mitigação |
|------|-----------|
| Injection | SQLAlchemy ORM (sem SQL cru), Pydantic valida entradas |
| Broken Auth | JWT curto, segredos rotacionáveis via `.env` |
| Sensitive Data | TLS, dados de saúde criptografados a nível de coluna (Fase 2, `pgcrypto`) |
| XML/XXE | API JSON; nada de XML |
| Broken Access | Endpoints admin protegidos por JWT + escopo |
| Misconfig | Docker images mínimas, `docs_url` desabilitado em prod |
| XSS | API retorna JSON; frontend escapa por padrão (Next.js) |
| Insecure Deserialization | Pydantic estrito |
| Vulnerable Components | Dependabot + `pip-audit` no CI (futuro) |
| Insufficient Logging | Logs JSON com `request_id`, retenção mínima 30 dias |
