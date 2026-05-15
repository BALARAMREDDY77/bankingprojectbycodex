#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-/opt/enterprise-ai-banking}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
PUBLIC_BASE_URL="${PUBLIC_BASE_URL:-http://127.0.0.1}"

cd "${APP_DIR}"

docker compose -f "${COMPOSE_FILE}" ps

curl --fail --silent --show-error "${PUBLIC_BASE_URL}/health" >/dev/null
curl --fail --silent --show-error "${PUBLIC_BASE_URL}/api/v1/health/live" >/dev/null
docker compose -f "${COMPOSE_FILE}" exec -T backend python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/ready', timeout=5)"

echo "EC2 deployment health checks passed."
