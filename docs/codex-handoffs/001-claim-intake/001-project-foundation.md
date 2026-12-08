# 001 — Project foundation

- Phase: 001 Claim Intake
- Status: Implemented; local code gates passed, container verification blocked by unavailable Docker
- Owner approval/date: 2026-12-08, approved proposed stack and first implementation step in ChatGPT.
- Dependencies: AGENTS.md, docs/PROJECT_CONTEXT.md, docs/COMPETENCY_MAP.md, docs/decisions/001-claim-intake-and-stack.md, workspace.dsl, workspace2.dsl, README.md.
- Competency IDs: C01.01, C01.02, C01.03, C01.04, C01.05, C01.06, C02.01, C02.07, C10.05, C09.07; infrastructure and observability evidence mapped to exact C14/C15 IDs after reading map.
- Revision: initial

## Discussion context
Build a reproducible, typed, tested foundation for claims intake. Keep both architecture models intact. Owner learns execution rather than just generating code. Approved stack and durable intake direction are in ADR 001.

## Engineering concepts and learning objectives
Explain ASGI request lifecycle, app factory and dependency injection, configuration vs secrets, environment vs container, dependency lockfiles, module boundaries, unit vs integration tests, liveness vs readiness. Explain async I/O without equating async with durable jobs.

## Decisions and alternatives
Use Python/FastAPI/Pydantic, uv lockfile, Ruff, mypy and pytest. PostgreSQL/SQLAlchemy 2.x/Alembic and S3-compatible storage are approved for subsequent integration. Proposed initial modular monolith; no microservices or paid provisioning. Select supported Python minor and reproducible base image after checking compatibility, document rationale and pin versions; no arbitrary latest tags. Docker Compose initially runs the API only; database and storage services arrive in their own handoffs. This is a deliberately narrow foundation, not a simulated complete pipeline.

## Implementation requirements
1. Inspect repository and existing instructions; preserve DSL and README architecture content, avoid overwriting unrelated changes.
2. Establish src-layout Python package, typed settings with environment overrides, explicit app factory, clear API/application/domain/infrastructure boundaries without empty abstractions or invented business logic. Keep initial code minimal.
3. pyproject.toml and uv.lock, pinned Python version, Ruff format/lint, mypy and pytest configuration. Provide .gitignore, .dockerignore and safe .env.example; never commit secrets.
4. Implement GET /health/live and GET /health/ready; readiness reflects only implemented dependencies and startup state, not future DB/storage. Document JSON contracts and non-ready 503 behavior; no sensitive configuration in response. Add structured logging with request correlation ID and no request bodies or credentials. Validate externally supplied request IDs or generate safe IDs.
5. Dockerfile and Compose with reproducible image base, non-root runtime, health check, minimal permissions and local-only published port by default. No real external services or medical data. Document local uv and container commands for Windows PowerShell and Linux.
6. Add deterministic automated tests and CI checks for lockfile, formatting, linting, types and tests. Pin CI actions appropriately; avoid secrets and paid external services. Keep test execution independent of cloud.
7. Document folder structure, actual execution trace, commands, limitations and decisions. Preserve original architecture documents; ADR refinement already recorded; DSL updates deferred to relevant feature handoffs.

## Out of scope
No claims API, database schema/migrations, actual DB or object storage integration, jobs, OCR, LLM, LangGraph, admin panel, authentication implementation, email, frontend or deployment. Do not implement task 002 onward. Do not introduce dummy health checks that falsely claim these services are connected.

## Security, privacy, reliability and observability
Use synthetic inputs only. Fail clearly on invalid configuration. Avoid logging tokens, bodies or secrets. Non-root container and least privilege. Health responses reveal only necessary status. No claim of production readiness. Document remaining security controls.

## Acceptance criteria and tests
- From clean checkout uv sync --locked succeeds; record exact Python and dependency versions.
- uv run ruff check ., uv run ruff format --check ., uv run mypy <actual source scope>, uv run pytest succeed; report counts and outputs.
- Tests verify liveness 200, readiness 200 when ready and 503 when not ready, configuration overrides/invalid configuration, request correlation behavior and no sensitive settings in health output.
- Docker Compose config validates; build and start API; verify both health endpoints from host; verify runtime user is non-root. Stop containers. If Docker unavailable, report blocker and exact unrun tests, do not mark fully verified.
- CI configuration runs equivalent static/test gates; do not claim hosted CI passed without actual run.
- Review git diff for secrets and unrelated changes. Commit scoped changes on authorized branch, no force push. Report whether pushed.

## Learner verification
Walk owner through browser/HTTP -> ASGI server -> FastAPI routing -> handler -> response, app factory, settings, correlation middleware and container process. Ask owner to explain readiness vs liveness, why uv.lock matters, why async is not durable background work. Independent exercise: modify readiness dependency state, predict and demonstrate 503, add or adjust a test, then restore normal readiness. Explain a deliberate invalid setting failure. Capture evidence only after owner independently demonstrates; no automatic competency advancement.

## Codex implementation report (fill after execution)

Implemented on 2026-12-08. Runtime code is under `src/claims_foundation/`; tests are under
`tests/`; packaging and delivery files are `pyproject.toml`, `uv.lock`, `.python-version`,
`Dockerfile`, `compose.yaml`, and `.github/workflows/ci.yml`. Operational and learning detail is in
`docs/engineering-notes/001-project-foundation.md`; README contains the user-facing contracts,
commands, execution flow, and folder structure. The two DSL models were not changed.

Selected Python 3.11 because all direct dependencies declare Python 3.11 support and the available
local interpreter is 3.11.9. The container uses the same patch version with a digest-pinned Debian
slim base. uv 0.9.28 is pinned locally, in CI, and as the container install source. Direct versions:
FastAPI 0.165.2, Pydantic Settings 2.16.4, Uvicorn 0.56.0, HTTPX2 2.18.1, mypy 2.4.1, pytest
9.2.0, Ruff 0.17.6, and Hatchling 1.33.0; `uv.lock` pins 32 resolved packages.

Observed verification:

- `uv sync --locked`: passed; 32 packages resolved/audited after the final lock update.
- `uv run ruff check .`: passed, “All checks passed!”.
- `uv run ruff format --check .`: passed, 27 files already formatted.
- `uv run mypy src tests`: passed, no issues in 17 source files.
- `uv run pytest`: passed, 9 tests in 0.12 seconds after the final dependency update, with no
  warnings. Tests cover 200 liveness, 200/503 readiness, settings overrides and invalid settings,
  correlation acceptance/replacement, allowlisted log fields, and no settings in health output.
- Actual local Uvicorn host probe on `127.0.0.1:8011`: liveness 200
  `{"status":"ok"}` with reflected safe ID `host-probe-001`; readiness 200
  `{"status":"ready"}` with generated 32-character ID. JSON completion logs contained only the
  allowlisted request metadata. Port 8000 was already occupied, so verification used 8011.
- Deliberate `CLAIMS_ENVIRONMENT=demo` execution: exited 1 with a Pydantic validation error listing
  only `local`, `test`, `staging`, and `production` as accepted values.
- `docker compose config`: not run successfully because `docker` is not installed. Consequently
  Compose validation, image build/start, host container probes, runtime UID confirmation, and
  container shutdown remain unverified. The implementation is not marked fully verified.
- Hosted GitHub Actions run `48098217628` exposed that `ubuntu-latest` had advanced to Ubuntu 26.04,
  where setup-python did not provide the pinned Python 3.11.9 build. The runner was consequently
  pinned to Ubuntu 24.04. Replacement run `48098604311` passed all checkout, toolchain, locked sync,
  lint, formatting, type-check, and test steps in the `quality` job.

Minor decisions within scope: OpenAPI/docs endpoints are disabled because this handoff exposes only
fixed health contracts; readiness models only lifespan startup; the container publishes to loopback,
drops all capabilities, uses a read-only root filesystem and UID/GID 10001. The uv source image is
version-tagged rather than digest-pinned and is recorded as a remaining supply-chain limitation.
There are no claims, persistence, storage, jobs, OCR, LLM, authentication, or handoff 002 changes.

Implementation commit: `eb01391` (`Implement audited project foundation for handoff 001`); CI
compatibility fix: `fdc2b8d`. Commits were pushed to `origin/main`. Learner status for
C01.01–C01.06, C02.01, C02.07, C09.07,
C10.05, C14.02, C14.04, and C15.01 remains N until independent owner demonstration.
