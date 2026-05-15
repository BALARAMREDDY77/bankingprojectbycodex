# CI/CD Production Hardening Review

Phase 12E reviews the CI/CD architecture for the enterprise AI banking platform and defines the
controls needed before the pipeline is used for regulated fintech production workloads.

This document is advisory and operational. It does not introduce Kubernetes, Terraform,
autoscaling, or new deployment automation.

## Current Pipeline Coverage

| Area | Current Control |
| --- | --- |
| Backend CI | Python 3.12, dependency install, environment validation, Ruff lint/format, Alembic migrations, pytest, backend Docker build. |
| Frontend CI | Node.js 22, dependency install, environment validation, lint, production build, artifact checks, Vite preview smoke test. |
| Docker builds | Backend and frontend Buildx matrix, GHCR-ready tagging, branch/tag/SHA tags, GitHub Actions layer cache. |
| EC2 deployment | Manual environment-scoped workflow, SSH deployment, Docker Compose update, optional backup, health validation, rollback metadata. |
| Infrastructure | Docker Compose with internal networks, named volumes, Nginx as the only public ingress point. |

## Security Review

Recommended hardening before production:

- Require pull requests into `main` with branch protection and CODEOWNERS review.
- Require backend CI, frontend CI, and Docker build checks before merge.
- Restrict who can trigger `production` deployments through GitHub protected environments.
- Require manual approval for production deployments.
- Disallow direct pushes to `main`.
- Enable repository secret scanning, push protection, and Dependabot security updates.
- Treat workflow files as high-risk code paths requiring platform/security review.
- Pin third-party GitHub Actions to immutable commit SHAs after the initial rapid-development phase.
- Add a scheduled dependency vulnerability scan for Python, Node, and container images.
- Add software bill of materials generation for production images.
- Add signed container provenance before production promotion.

## Secrets Management Review

Current design keeps production secrets out of the repository and uses GitHub environment secrets
for EC2 SSH access. That is a good baseline, but production fintech deployments need stricter
controls:

- Store `EC2_HOST`, `EC2_USER`, and `EC2_SSH_PRIVATE_KEY` as environment-scoped secrets, not repo-wide secrets.
- Keep `EC2_APP_DIR` and `PUBLIC_BASE_URL` as environment variables, not secrets.
- Rotate EC2 SSH deployment keys on a defined schedule and after personnel changes.
- Use a dedicated deployment user with least privilege on the EC2 host.
- Restrict the deployment key to the target host and avoid reusing it across environments.
- Keep application runtime secrets only in the EC2 `.env` file or a future secret manager.
- Set `.env` permissions to `600` and ownership to the deployment user.
- Avoid passing application secrets through GitHub Actions logs, job summaries, or command-line arguments.
- Plan migration to AWS Systems Manager Parameter Store or Secrets Manager when moving beyond single-host EC2.

## GitHub Actions Security Review

Required controls:

- Keep workflow permissions minimal. `contents: read` should be the default.
- Use `packages: write` only in the Docker build workflow that publishes images.
- Use `deployments: write` only in the EC2 deployment workflow.
- Use environment protection rules for `production`.
- Keep `pull_request_target` disabled unless there is a very specific reviewed need.
- Avoid executing untrusted PR code with secrets available.
- Keep deployment workflow manual until release governance is mature.
- Validate workflow inputs before shell usage.
- Shell-escape remote deployment variables before SSH execution.
- Run deployment workflows from trusted branches or tags only.

Recommended next improvements:

- Add OIDC-based cloud authentication for future AWS API usage instead of static cloud keys.
- Add workflow policy scanning with a tool such as zizmor or actionlint.
- Add CODEOWNERS entries for `.github/workflows/**`, `scripts/deployment/**`, and `infra/**`.
- Add a release approval template for production deployment records.

## Docker Security Review

Current strengths:

- Backend runtime uses Python slim and a non-root user.
- Frontend runtime uses Nginx static serving.
- Docker Compose applies `no-new-privileges` to public-facing application services.
- Nginx is the only public ingress in Compose.
- Images are tagged by ref and SHA rather than relying on mutable `latest`.

Required hardening:

- Scan backend and frontend images for vulnerabilities before promotion.
- Fail production promotion on critical or high vulnerabilities without an approved exception.
- Generate SBOMs for each release image.
- Sign images with a keyless signing flow such as Sigstore Cosign.
- Record image digests in deployment metadata.
- Prefer deploying immutable digests over mutable tags.
- Add `read_only: true` where possible and explicit writable tmp/cache mounts where needed.
- Add resource limits for memory and CPU in the production Compose file.
- Add log rotation for Docker daemon or Compose services on EC2.

## Deployment Safety Review

Current EC2 deployment is a controlled single-host Docker Compose strategy. It is suitable for an
early production-style environment, but not yet a high-availability deployment.

Current safety controls:

- Manual workflow trigger.
- Environment selection.
- Optional backup before deployment.
- Dependency-aware restart order.
- Alembic migration execution during deployment.
- Final health validation.
- Rollback metadata.

Production hardening recommendations:

- Require a successful backup for production unless explicitly waived.
- Add a migration preflight step that checks current and target Alembic revisions.
- Split destructive database changes into expand, migrate, and contract releases.
- Block deployment if the working tree on EC2 has uncommitted changes.
- Record deployment logs, commit SHA, operator, environment, and image digests.
- Add a post-deploy observation window before declaring success.
- Add automatic rollback only after rollback has been proven safe for the database migration model.
- Keep production deployment concurrency at one run per environment.

## Rollback Strategy Review

Current rollback support checks out the previous Git ref, rebuilds, restarts, and validates health.
That is useful, but database compatibility is the deciding factor for safe fintech rollback.

Required production rules:

- Every production deploy must document whether database rollback is compatible.
- Destructive migrations require a separate approval and backup verification.
- Restore drills must be practiced before production launch.
- Rollback should use the exact previous image digests once digest-based deployment is introduced.
- Backups must be copied off-host to durable storage.
- Rollback decision authority should be defined before incidents occur.

## Deployment Reliability Improvements

Recommended additions:

- Add EC2 disk space preflight checks before build and backup.
- Add Docker daemon health checks before deployment.
- Add container log tailing on deployment failure.
- Add health checks for `/api/v1/health/ready`, Nginx `/health`, and frontend static route.
- Add deployment timeout thresholds and incident escalation instructions.
- Add cron-based backup verification or a scheduled backup workflow.
- Add retention policy for local backups and Docker images.
- Add alerting for failed deployments, failed health checks, disk pressure, and container restarts.

## Missing Security Recommendations

Before regulated production use, add:

- SAST for backend and frontend code.
- Dependency vulnerability scanning for Python and Node dependencies.
- Container image vulnerability scanning.
- Secret scanning with push protection.
- License compliance scanning.
- SBOM generation and artifact retention.
- Artifact signing and provenance.
- Audit log retention for GitHub deployment events.
- GitHub environment approval history retention.
- Formal incident response runbooks.

## CI/CD Best Practices

- Keep CI fast, deterministic, and path-scoped.
- Keep CD manual and approval-gated until operational maturity improves.
- Separate validation, image generation, and deployment workflows.
- Promote immutable artifacts rather than rebuilding from source during deployment when possible.
- Keep branch deployments and production deployments visibly distinct.
- Use SHA tags for traceability and semver tags for releases.
- Never use mutable `latest` for production.
- Treat workflow edits as production-impacting changes.
- Keep deployment scripts idempotent and safe to rerun.

## Deployment Safety Checklist

Before deployment:

- CI passed for backend and frontend.
- Docker build workflow passed.
- Target branch, tag, or SHA is approved.
- Production environment approval is granted.
- `.env` exists on EC2 and is permissioned `600`.
- Backup setting is enabled for production.
- Disk space is sufficient for images and backups.
- Database migration risk is reviewed.
- Rollback path is documented.

During deployment:

- Backup completes successfully.
- Compose config validates.
- Images build successfully.
- Backend starts before migrations.
- Alembic migrations complete.
- Frontend and Nginx restart successfully.
- Health checks pass through Nginx and backend readiness.

After deployment:

- Record deployed Git SHA.
- Record image tags or digests.
- Check container restart counts.
- Review backend and Nginx logs for errors.
- Confirm critical user journeys.
- Keep rollback metadata until the next successful deployment.

## Production Deployment Checklist

- Branch protection is enabled.
- Required CI checks are enforced.
- Production GitHub environment has required reviewers.
- Deployment secrets are environment-scoped.
- EC2 SSH access is restricted by IP.
- EC2 host has unattended security updates.
- Docker and Compose are current.
- Nginx is the only public ingress.
- PostgreSQL and Redis ports are not public.
- Backups are tested and copied off-host.
- Incident contacts and rollback authority are defined.
- Monitoring and alerting are planned for the next phase.

## Recommended Next Phase

The next production hardening phase should add security scanning and release governance:

- CODEOWNERS and branch protection documentation
- Dependabot configuration
- actionlint or workflow policy scanning
- Python and Node dependency scanning
- container vulnerability scanning
- SBOM generation
- image signing and provenance
