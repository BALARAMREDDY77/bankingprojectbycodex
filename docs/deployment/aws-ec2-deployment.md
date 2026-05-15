# AWS EC2 Deployment Guide

Phase 11E defines a single-instance AWS EC2 deployment path for the enterprise AI banking
platform using Docker Compose, Nginx, PostgreSQL, and Redis. It is intended for production-style
pilot environments, demos, and controlled deployments before managed database, autoscaling, or
Kubernetes phases are introduced.

This guide does not define Kubernetes, Terraform, autoscaling groups, or managed AWS services.

## Target Architecture

```text
Internet
  |
AWS Security Group: 22, 80, optional 443
  |
Ubuntu EC2 host
  |
Docker Compose
  |
Nginx reverse proxy -> frontend container
                    -> backend FastAPI container
backend container   -> PostgreSQL container
                    -> Redis container
```

Only Nginx should publish a public port. Backend, frontend, PostgreSQL, and Redis communicate
through Docker networks defined in `docker-compose.yml`.

## Recommended EC2 Baseline

- AMI: Ubuntu Server 24.04 LTS or 22.04 LTS
- Instance size: `t3.medium` minimum for a demo, `t3.large` or better for heavier OCR/AI workloads
- Root volume: 40 GB gp3 minimum
- Security group inbound:
  - SSH `22/tcp` from trusted office/VPN IPs only
  - HTTP `80/tcp` from required client ranges
  - HTTPS `443/tcp` reserved for a later SSL phase
- Security group outbound: allow required package, GitHub, container registry, and API access
- IAM role: least-privilege role for future secrets/log shipping; no broad admin role on the host

## Initial Host Setup

SSH into the server as the default Ubuntu user:

```bash
ssh -i <key.pem> ubuntu@<ec2-public-ip>
```

Clone the repository and run the host bootstrap script:

```bash
git clone https://github.com/BALARAMREDDY77/bankingprojectbycodex.git /opt/enterprise-ai-banking
cd /opt/enterprise-ai-banking
sudo bash scripts/deployment/ec2-bootstrap.sh
```

Log out and back in so Docker group membership is applied.

## Environment Setup

Create the production environment file from the example:

```bash
cd /opt/enterprise-ai-banking
cp .env.example .env
chmod 600 .env
```

Set production values before deployment:

```text
APP_ENV=production
APP_DEBUG=false
APP_CORS_ORIGINS=http://<domain-or-public-ip>
NGINX_PORT=80
VITE_API_BASE_URL=/api/v1
SECURE_COOKIE=true
JWT_SECRET_KEY=<high-entropy-secret>
POSTGRES_PASSWORD=<high-entropy-password>
LANGSMITH_TRACING=false
```

Do not commit `.env`. Store the production copy through your operating procedure or secret manager.

## Deployment Workflow

From the EC2 host:

```bash
cd /opt/enterprise-ai-banking
bash scripts/deployment/ec2-deploy.sh
```

The script:

1. validates that `.env` exists
2. optionally fetches the requested branch
3. builds containers through Docker Compose
4. starts services in detached mode
5. runs Alembic migrations inside the backend container
6. prints service status
7. runs the health-check helper

To deploy a specific branch:

```bash
DEPLOY_BRANCH=codex/phase-11e-ec2-deployment bash scripts/deployment/ec2-deploy.sh
```

## Health Checks

Run:

```bash
bash scripts/deployment/ec2-healthcheck.sh
```

Expected checks:

- Compose service status
- Nginx public health endpoint
- Backend liveness through Nginx
- Backend readiness inside the Docker network

## Backup Workflow

Before deployments and schema changes, run:

```bash
bash scripts/deployment/ec2-backup.sh
```

Backups are written to `/opt/enterprise-ai-banking-backups` by default and include:

- PostgreSQL custom-format dump
- Redis RDB snapshot copy when available
- backend document volume archive

Move backups to durable storage such as S3 using an approved operational process.

## Firewall Recommendations

Use both AWS Security Groups and Ubuntu UFW:

```bash
sudo ufw status verbose
```

Recommended host policy:

- deny incoming by default
- allow outgoing by default
- allow SSH from a trusted CIDR only
- allow HTTP, and later HTTPS
- do not expose PostgreSQL, Redis, backend, or frontend container ports publicly

## Secure Operations Checklist

- Rotate `JWT_SECRET_KEY` and database passwords before production use.
- Restrict SSH by source IP and disable password SSH login.
- Keep the EC2 host patched with unattended security updates.
- Use `docker compose ps` and `docker compose logs` for operational visibility.
- Run backups before migrations.
- Keep `.env` permissions at `600`.
- Avoid storing production secrets in shell history.
- Use the Nginx reverse proxy as the only public ingress point.

## Rollback

For application rollback:

```bash
cd /opt/enterprise-ai-banking
git fetch origin
git switch <previous-known-good-branch-or-tag>
bash scripts/deployment/ec2-deploy.sh
```

If a migration introduced a breaking schema change, restore from a verified PostgreSQL backup
before redeploying the previous application version.
