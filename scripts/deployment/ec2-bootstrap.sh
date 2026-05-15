#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script with sudo: sudo bash scripts/deployment/ec2-bootstrap.sh" >&2
  exit 1
fi

APP_USER="${APP_USER:-ubuntu}"
SSH_ALLOWED_CIDR="${SSH_ALLOWED_CIDR:-}"

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  ca-certificates \
  curl \
  git \
  gnupg \
  lsb-release \
  ufw \
  unattended-upgrades

install -m 0755 -d /etc/apt/keyrings
if [[ ! -f /etc/apt/keyrings/docker.gpg ]]; then
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
  chmod a+r /etc/apt/keyrings/docker.gpg
fi

. /etc/os-release
cat >/etc/apt/sources.list.d/docker.list <<EOF
deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable
EOF

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  docker-ce \
  docker-ce-cli \
  containerd.io \
  docker-buildx-plugin \
  docker-compose-plugin

systemctl enable --now docker
usermod -aG docker "${APP_USER}"

DEBIAN_FRONTEND=noninteractive dpkg-reconfigure -plow unattended-upgrades

ufw default deny incoming
ufw default allow outgoing
if [[ -n "${SSH_ALLOWED_CIDR}" ]]; then
  ufw allow from "${SSH_ALLOWED_CIDR}" to any port 22 proto tcp
else
  ufw allow OpenSSH
fi
ufw allow 80/tcp
ufw --force enable

mkdir -p /opt/enterprise-ai-banking-backups
chown "${APP_USER}:${APP_USER}" /opt/enterprise-ai-banking-backups

docker version
docker compose version
ufw status verbose

echo "EC2 host bootstrap complete. Log out and back in before running Docker as ${APP_USER}."
