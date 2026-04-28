# Infra — Caminhada Noturna

Tudo o que faz a aplicação rodar em produção (Hostinger VPS) e localmente.

## Local

```powershell
copy .env.example .env
docker compose up --build
```

API em http://localhost:8000/docs.

## VPS Hostinger (Ubuntu 22.04+)

1. **Provisionar uma vez** (como root):
   ```bash
   curl -fsSL https://raw.githubusercontent.com/<owner>/<repo>/main/infra/scripts/bootstrap-vps.sh | bash
   ```
   Instala Docker, UFW, fail2ban, atualizações automáticas, cria o usuário `caminhada`.

2. **Clonar e configurar**:
   ```bash
   su - caminhada
   git clone git@github.com:<owner>/<repo>.git /opt/caminhada
   cd /opt/caminhada/infra
   cp .env.example .env
   nano .env
   ```

3. **Subir**:
   ```bash
   bash scripts/deploy.sh
   ```

4. **DNS**: aponte `api.caminhadanoturna.com` (registro A) para o IP do VPS. O Caddy obtém o certificado HTTPS automaticamente.

## Backup

Os volumes ficam em `infra/data/postgres` e `infra/data/redis`. Recomendado:

```bash
# Cron diário em /etc/cron.daily/caminhada-backup
docker compose -f /opt/caminhada/infra/docker-compose.yml exec -T db \
  pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" | gzip > /opt/caminhada/backups/db-$(date +%F).sql.gz
```
