#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-/opt/enterprise-ai-banking}"
DEPLOY_REF="${DEPLOY_REF:-main}"
DEPLOY_ENVIRONMENT="${DEPLOY_ENVIRONMENT:-staging}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
RUN_BACKUP="${RUN_BACKUP:-true}"
PUBLIC_BASE_URL="${PUBLIC_BASE_URL:-http://127.0.0.1}"
RELEASE_STATE_DIR="${RELEASE_STATE_DIR:-${APP_DIR}/.deploy}"

cd "${APP_DIR}"

if [[ ! -f ".env" ]]; then
  echo "Missing ${APP_DIR}/.env. Configure production secrets on the EC2 host before deployment." >&2
  exit 1
fi

mkdir -p "${RELEASE_STATE_DIR}"

previous_ref="$(git rev-parse --verify HEAD)"
deploy_started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
  echo "previous_ref=${previous_ref}"
  echo "target_ref=${DEPLOY_REF}"
  echo "environment=${DEPLOY_ENVIRONMENT}"
  echo "started_at=${deploy_started_at}"
} >"${RELEASE_STATE_DIR}/rollback.env"

if [[ "${RUN_BACKUP}" == "true" ]]; then
  bash scripts/deployment/ec2-backup.sh
fi

git fetch --tags origin
if git fetch origin "${DEPLOY_REF}"; then
  git switch --detach FETCH_HEAD
else
  git switch --detach "${DEPLOY_REF}"
fi

docker compose -f "${COMPOSE_FILE}" config >/tmp/enterprise-ai-banking-compose.yml
docker compose -f "${COMPOSE_FILE}" build

docker compose -f "${COMPOSE_FILE}" up -d --no-deps --remove-orphans postgres redis
docker compose -f "${COMPOSE_FILE}" up -d --no-deps --remove-orphans backend
docker compose -f "${COMPOSE_FILE}" exec -T backend alembic upgrade head
docker compose -f "${COMPOSE_FILE}" up -d --no-deps --remove-orphans frontend
docker compose -f "${COMPOSE_FILE}" up -d --no-deps --remove-orphans nginx

APP_DIR="${APP_DIR}" COMPOSE_FILE="${COMPOSE_FILE}" PUBLIC_BASE_URL="${PUBLIC_BASE_URL}" bash scripts/deployment/ec2-healthcheck.sh

current_ref="$(git rev-parse --verify HEAD)"
{
  echo "deployed_ref=${current_ref}"
  echo "environment=${DEPLOY_ENVIRONMENT}"
  echo "deployed_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} >"${RELEASE_STATE_DIR}/current.env"

docker compose -f "${COMPOSE_FILE}" ps
echo "Deployment completed for ${DEPLOY_ENVIRONMENT} at ${current_ref}."
