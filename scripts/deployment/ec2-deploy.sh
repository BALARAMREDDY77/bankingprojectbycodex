#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-/opt/enterprise-ai-banking}"
DEPLOY_BRANCH="${DEPLOY_BRANCH:-}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"

cd "${APP_DIR}"

if [[ ! -f ".env" ]]; then
  echo "Missing ${APP_DIR}/.env. Create it from .env.example and set production values." >&2
  exit 1
fi

if [[ -n "${DEPLOY_BRANCH}" ]]; then
  git fetch origin "${DEPLOY_BRANCH}"
  git switch "${DEPLOY_BRANCH}"
  git pull --ff-only origin "${DEPLOY_BRANCH}"
fi

docker compose -f "${COMPOSE_FILE}" config >/tmp/enterprise-ai-banking-compose.yml
docker compose -f "${COMPOSE_FILE}" build
docker compose -f "${COMPOSE_FILE}" up -d --remove-orphans

docker compose -f "${COMPOSE_FILE}" exec -T backend alembic upgrade head
docker compose -f "${COMPOSE_FILE}" ps

bash scripts/deployment/ec2-healthcheck.sh
