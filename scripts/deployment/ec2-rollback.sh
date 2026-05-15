#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-/opt/enterprise-ai-banking}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
PUBLIC_BASE_URL="${PUBLIC_BASE_URL:-http://127.0.0.1}"
RELEASE_STATE_DIR="${RELEASE_STATE_DIR:-${APP_DIR}/.deploy}"

cd "${APP_DIR}"

if [[ ! -f "${RELEASE_STATE_DIR}/rollback.env" ]]; then
  echo "No rollback metadata found at ${RELEASE_STATE_DIR}/rollback.env." >&2
  exit 1
fi

# shellcheck disable=SC1090
source "${RELEASE_STATE_DIR}/rollback.env"

if [[ -z "${previous_ref:-}" ]]; then
  echo "Rollback metadata does not contain previous_ref." >&2
  exit 1
fi

git fetch --tags origin
git switch --detach "${previous_ref}"

docker compose -f "${COMPOSE_FILE}" config >/tmp/enterprise-ai-banking-compose.yml
docker compose -f "${COMPOSE_FILE}" build
docker compose -f "${COMPOSE_FILE}" up -d --remove-orphans

APP_DIR="${APP_DIR}" COMPOSE_FILE="${COMPOSE_FILE}" PUBLIC_BASE_URL="${PUBLIC_BASE_URL}" bash scripts/deployment/ec2-healthcheck.sh

echo "Rollback completed to ${previous_ref}."
