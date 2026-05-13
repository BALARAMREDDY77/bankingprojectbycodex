# Enterprise AI Banking Platform

Phase 1 foundation for a production-grade enterprise AI banking platform. This scaffold is a
modular monolith built to preserve clean domain boundaries and allow later extraction into
microservices without rewriting the platform core.

## Architecture

- Backend: FastAPI, Python 3.12, async SQLAlchemy, Alembic, Pydantic v2, pydantic-settings.
- Frontend: React, Vite, TypeScript, TailwindCSS, shadcn-compatible structure, React Query,
  Zustand, React Router, i18n preparation.
- Infrastructure: Docker Compose, PostgreSQL, Redis, Nginx reverse proxy, shared network,
  persistent volumes, health checks, restart policies.

## Repository Layout

```text
backend/     FastAPI modular monolith foundation
frontend/    React enterprise application shell
infra/       Nginx and container infrastructure assets
docs/        Architecture and delivery documentation
scripts/     Operational scripts reserved for later phases
```

## Backend Modules

- `app/config`: environment-aware settings and secure configuration loading.
- `app/core`: dependency wiring, lifespan events, Redis client preparation.
- `app/api`: API-first versioned routers under `/api/v1`.
- `app/modules`: domain-driven module boundaries. `base` is the template only.
- `app/db`: async SQLAlchemy engine, sessions, and Alembic metadata.
- `app/exceptions`: application exception hierarchy and global handlers.
- `app/logging`: structured JSON logging setup.
- `app/middleware`: correlation ID and rate-limit preparation.
- `app/services` and `app/repositories`: service and persistence abstraction layers.

## Frontend Modules

- `src/app`: application composition, router, and providers.
- `src/components`: shared UI primitives and shell-level components.
- `src/features`: future feature-owned modules.
- `src/layouts`: layout system.
- `src/routes`: public/protected route preparation.
- `src/services`: API and form integration layers.
- `src/store`: global state preparation.
- `src/i18n`, `src/styles`, `src/config`: localization, design tokens, and runtime config.

## Local Development

1. Copy environment values:

```bash
cp .env.example .env
```

2. Start the full stack:

```bash
docker compose up --build
```

3. Open services:

- Frontend: `http://localhost:3000`
- Backend health: `http://localhost:8000/api/v1/health/live`
- OpenAPI: `http://localhost:8000/docs`
- Nginx gateway: `http://localhost:8080`

## Production Compose

```bash
docker compose -f docker-compose.prod.yml up --build -d
```

Production values must be supplied through `.env` or the deployment secret manager. Do not
commit real secrets.

## Environment Variables

- `APP_ENV`: `development`, `staging`, `production`, or `test`.
- `APP_CORS_ORIGINS`: comma-separated allowed origins.
- `POSTGRES_*`: PostgreSQL database, user, password, host, and port.
- `REDIS_*`: Redis host, port, and logical DB.
- `VITE_API_BASE_URL`: frontend API base URL.

## Engineering Notes

This phase intentionally does not implement authentication, authorization, banking workflows,
AI agents, LangChain, LangGraph, vector databases, payment systems, or external integrations.
The goal is the enterprise foundation: boundaries, wiring, lifecycle, observability, and
deployment structure.
