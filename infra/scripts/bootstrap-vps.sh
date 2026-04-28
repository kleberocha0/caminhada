#!/usr/bin/env bash
# Provisionamento inicial do VPS Hostinger (Ubuntu 22.04+).
# Executar UMA vez como root: bash infra/scripts/bootstrap-vps.sh
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Rode como root." >&2; exit 1
fi

APP_USER=${APP_USER:-caminhada}
APP_DIR=/opt/caminhada

echo "==> Pacotes base"
apt-get update -y
apt-get install -y --no-install-recommends \
  ca-certificates curl gnupg ufw fail2ban git unattended-upgrades

echo "==> Atualizações de segurança automáticas"
dpkg-reconfigure -f noninteractive unattended-upgrades

echo "==> Firewall (apenas SSH/HTTP/HTTPS)"
ufw default deny incoming
ufw default allow outgoing
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo "==> Docker Engine"
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

echo "==> Usuário de aplicação"
id -u "$APP_USER" >/dev/null 2>&1 || useradd -m -s /bin/bash "$APP_USER"
usermod -aG docker "$APP_USER"

echo "==> Diretório /opt/caminhada"
mkdir -p "$APP_DIR"
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

echo
echo "Pronto. Próximos passos:"
echo "  1) su - $APP_USER"
echo "  2) git clone <repo> $APP_DIR && cd $APP_DIR/infra"
echo "  3) cp .env.example .env && editar"
echo "  4) bash ../infra/scripts/deploy.sh"
