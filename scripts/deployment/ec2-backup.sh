#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-/opt/enterprise-ai-banking}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
BACKUP_DIR="${BACKUP_DIR:-/opt/enterprise-ai-banking-backups}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
TARGET_DIR="${BACKUP_DIR}/${STAMP}"

cd "${APP_DIR}"
mkdir -p "${TARGET_DIR}"

docker compose -f "${COMPOSE_FILE}" exec -T postgres sh -c \
  'pg_dump -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" --format=custom --file="$1"' \
  sh "/tmp/postgres-${STAMP}.dump"
docker compose -f "${COMPOSE_FILE}" cp "postgres:/tmp/postgres-${STAMP}.dump" "${TARGET_DIR}/postgres.dump"
docker compose -f "${COMPOSE_FILE}" exec -T postgres rm -f "/tmp/postgres-${STAMP}.dump"

if docker compose -f "${COMPOSE_FILE}" exec -T redis test -f /data/dump.rdb; then
  docker compose -f "${COMPOSE_FILE}" cp redis:/data/dump.rdb "${TARGET_DIR}/redis-dump.rdb"
fi

docker run --rm \
  --volumes-from "$(docker compose -f "${COMPOSE_FILE}" ps -q backend)" \
  -v "${TARGET_DIR}:/backup" \
  alpine:3.20 \
  tar -czf "/backup/backend-documents.tar.gz" -C /app/var/documents .

chmod -R go-rwx "${TARGET_DIR}"
echo "Backup written to ${TARGET_DIR}"
