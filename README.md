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
- `app/modules/auth`: JWT authentication, refresh-token rotation, RBAC dependencies,
  Redis-backed sessions, brute-force protection, and suspicious-login detection.
- `app/security`: password hashing, token utilities, upload validation, and malware scan placeholders.
- `app/audit`: structured security audit event persistence.
- `app/modules`: domain-driven module boundaries. `base` is the template only.
- `app/db`: async SQLAlchemy engine, sessions, and Alembic metadata.
- `app/exceptions`: application exception hierarchy and global handlers.
- `app/logging`: structured JSON logging setup.
- `app/middleware`: correlation IDs, Redis rate limiting, CSRF protection, secure headers,
  and request validation.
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

## Customer Frontend

Phase 8 adds the customer-facing fintech frontend:

- login and registration screens
- protected customer dashboard shell
- bank selector and multilingual preference support
- document upload UX with progress indication
- loan eligibility gauges
- AI chat assistant interface with streaming-ready service abstraction
- application tracking timeline
- analytics charts, fraud risk meters, transaction charts, and financial trend graphs
- alerts center and profile/settings pages

The UI uses React, TypeScript, TailwindCSS, shadcn-compatible primitives, Zustand, and Recharts.
It is intentionally enterprise-oriented: compact navigation, accessible form labels, restrained
visual styling, and modular feature folders.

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

## AWS EC2 Deployment

Phase 11E adds a Docker Compose deployment path for Ubuntu EC2 hosts. The guide covers secure
host setup, Docker installation, environment configuration, deployment, health checks, backups,
and firewall recommendations.

See `docs/deployment/aws-ec2-deployment.md`.

## CI/CD Hardening

Phase 12E documents production hardening guidance for the backend CI, frontend CI, Docker build,
and EC2 deployment workflows, including secrets management, deployment safety, rollback, Docker
security, and fintech readiness checklists.

See `docs/deployment/cicd-production-hardening.md`.

## Environment Variables

- `APP_ENV`: `development`, `staging`, `production`, or `test`.
- `APP_CORS_ORIGINS`: comma-separated allowed origins.
- `POSTGRES_*`: PostgreSQL database, user, password, host, and port.
- `POSTGRES_POOL_SIZE`, `POSTGRES_MAX_OVERFLOW`, `POSTGRES_POOL_TIMEOUT_SECONDS`,
  `POSTGRES_POOL_RECYCLE_SECONDS`: async SQLAlchemy connection pool controls.
- `REDIS_*`: Redis host, port, and logical DB.
- `VITE_API_BASE_URL`: frontend API base URL.
- `JWT_SECRET_KEY`: signing key for access tokens. Use a secret manager outside local dev.
- `ACCESS_TOKEN_TTL_MINUTES` and `REFRESH_TOKEN_TTL_DAYS`: token lifetime policy.
- `MAX_LOGIN_ATTEMPTS` and `LOGIN_LOCKOUT_SECONDS`: brute-force controls.
- `RATE_LIMIT_REQUESTS` and `RATE_LIMIT_WINDOW_SECONDS`: Redis-backed rate limit policy.
- `ALLOWED_UPLOAD_CONTENT_TYPES` and `MAX_UPLOAD_SIZE_BYTES`: secure upload validation policy.
- `DOCUMENT_STORAGE_ROOT`: local root for raw and processed document artifacts.
- `OCR_LANGUAGES` and `OCR_RENDER_DPI`: Tesseract OCR language pack and scanned PDF render policy.
- `DOCUMENT_CHUNK_SIZE`, `DOCUMENT_CHUNK_OVERLAP`, `DOCUMENT_PROCESSING_MAX_RETRIES`:
  ingestion pipeline chunking and retry controls.

## Authentication And Security

Phase 2 adds banking-grade authentication foundations without implementing business workflows.
Available APIs live under `/api/v1/auth`:

- `POST /login`: validates credentials, records audit events, detects suspicious IP changes,
  creates a Redis session, and returns JWT access plus refresh tokens.
- `POST /refresh`: rotates refresh tokens and revokes the token family if reuse is detected.
- `POST /logout`: invalidates the Redis session, blacklists the active access token, and revokes
  the supplied refresh token.
- `GET /me`: returns the authenticated principal.

RBAC is exposed through FastAPI dependencies and service-layer decorators for the roles
`customer`, `employee`, `admin`, and `fraud_reviewer`. Users are expected to be provisioned by
an administrative process in a later phase; no registration UI or banking business flow is included.

## Database Architecture

Phase 3 adds normalized PostgreSQL models and migrations for:

- `users`, `banks`, `loan_applications`, `uploaded_documents`, `fraud_reports`
- `ai_reports`, `chat_history`, `alerts`, `transactions`, `audit_logs`
- `agent_traces`, `system_metrics`

The SQLAlchemy layer uses UUID primary keys, timestamp tracking, soft-delete fields where
appropriate, audit actor fields, relationship mappings, and targeted indexes for high-volume
queries. Repositories are async-first and soft-delete aware by default.

Run migrations from the backend folder:

```bash
alembic upgrade head
```

## Document Ingestion

Phase 4 adds an enterprise document pipeline for Aadhaar, PAN, salary slips, bank statements,
and loan application PDFs:

```text
Upload -> Validation -> OCR -> Cleaning -> Metadata extraction -> Chunking -> Embedding preparation
```

The upload API is available at `POST /api/v1/documents/upload` and requires authentication.
Uploaded files are validated by content type and size, passed through a malware-scan placeholder,
stored through the file storage abstraction, and processed asynchronously in a background worker.

OCR supports native PDFs through `pdfplumber`, scanned/image PDFs through `PyMuPDF` rendering,
and image documents through Tesseract. The pipeline stores derived text, chunks, and embedding
preparation payloads as artifacts rather than implementing RAG retrieval or AI orchestration.

## RAG Foundation

Phase 5 adds the scalable RAG substrate without business agents or LangGraph workflows:

- pgvector-backed `knowledge_bases`, `vector_chunks`, and embedding cache tables
- bank-specific retrieval contexts and metadata filters
- semantic retrieval, BM25 retrieval, hybrid scoring, and lightweight reranking
- PostgreSQL HNSW vector index and GIN text/metadata indexes
- embedding service abstraction with cache-first behavior
- retrieval observability through persisted retrieval events

The backend retrieval endpoint is `POST /api/v1/rag/retrieve`. It is intended as an API-layer
foundation for later product workflows, not as a frontend dashboard or autonomous agent.

## LangGraph Orchestration

Phase 6 adds centralized async orchestration without business dashboards:

- typed graph state and structured orchestration outputs
- modular agent registration
- deterministic workflow definitions
- LangGraph lifecycle management and compiled graph caching
- retry and fallback policy services
- guardrail hooks and confidence scoring
- parallel execution support in workflow definitions
- tracing through the existing `agent_traces` table
- streaming orchestration updates via NDJSON

The orchestration APIs are:

- `POST /api/v1/orchestration/run`
- `POST /api/v1/orchestration/stream`

The default `deterministic_foundation` workflow is intentionally generic. Domain-specific banking,
fraud, loan, or document agents should be registered in later phases as separate modules.

## Banking AI Agents

Phase 7 adds production-shaped banking AI agent services using simulated banking logic only:

- KYC Verification Agent
- Fraud Detection Agent
- Transaction Analysis Agent
- Risk Scoring Agent
- Customer Support Agent
- Report Generation Agent

Each agent returns a typed Pydantic output with confidence scoring, explainability, escalation
metadata, multilingual context fields, bank-specific context, guardrail flags, and structured
data. Agents use secure deterministic prompt templates, isolated simulated tools, prompt injection
checks, hallucination mitigation notes, and RAG retrieval hooks.

Direct agent API:

```text
POST /api/v1/banking-agents/{agent_name}/run
```

Orchestration workflow:

```text
POST /api/v1/orchestration/run
workflow_name = banking_agent_review
```

No fake banking integrations are included.

## Admin Observability

Phase 9 adds an enterprise admin monitoring and analytics layer:

- fraud analytics and suspicious user monitoring
- AI metrics, latency monitoring, and agent execution traces
- security event monitoring and audit log APIs
- application metrics, risk trends, and bank-wise analytics
- LangSmith configuration metadata and tracing readiness
- role-restricted observability APIs under `/api/v1/admin/observability`
- admin frontend routes under `/admin`
- chart visualizations, filtering/search-ready layouts, and realtime NDJSON metric stream

The observability APIs are restricted to `admin`, `employee`, and `fraud_reviewer` roles.
The frontend uses static fallback demo data for visual continuity while the API integration layer
is available for live data wiring.

## Realtime Systems And Alerts

Phase 10 adds event-driven realtime infrastructure without Kafka, Kubernetes, microservices, or
external notification providers:

- Redis-backed queues for event workflows and background jobs
- event log persistence with idempotency keys for replay protection
- realtime fraud alert creation, prioritization, acknowledgement, and dismissal
- anomaly triggers for suspicious transactions, document verification failures, low AI confidence,
  suspicious logins, and risk threshold violations
- human escalation history, reviewer assignment, and manual override support
- provider-agnostic SMS/email/in-app notification architecture using mock providers
- queue monitoring and retry tracking
- RBAC-protected SSE streams for live fraud feeds and admin dashboard updates
- structured event tracing, latency-friendly queue records, and correlation IDs

Realtime APIs are exposed under `/api/v1/realtime`:

- `POST /events`
- `GET /alerts`
- `POST /alerts/{alert_id}/acknowledge`
- `POST /alerts/{alert_id}/dismiss`
- `POST /escalations`
- `POST /escalations/{escalation_id}/override`
- `GET /queues/{queue_name}`
- `GET /streams/{channel}`

The admin frontend includes a realtime alerts page at `/admin/realtime`.

## Engineering Notes

This phase intentionally does not implement authentication, authorization, banking workflows,
AI agents, LangChain, LangGraph, vector databases, payment systems, or external integrations.
The goal is the enterprise foundation: boundaries, wiring, lifecycle, observability, and
deployment structure.
