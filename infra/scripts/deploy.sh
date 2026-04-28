#!/usr/bin/env bash
# Deploy idempotente no VPS Hostinger.
# Uso (no servidor): bash infra/scripts/deploy.sh
set -euo pipefail

cd "$(dirname "$0")/../.."

echo "==> Atualizando código"
git fetch --all --prune
git reset --hard origin/main

echo "==> Subindo containers"
cd infra
docker compose pull || true
docker compose build --pull
docker compose up -d --remove-orphans

echo "==> Rodando migrations"
docker compose exec -T api alembic upgrade head

echo "==> Limpando imagens antigas"
docker image prune -f

echo "==> OK"
docker compose ps
