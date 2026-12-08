# Engineering note 001 — project foundation

Date: 2026-12-08

Approved scope: `docs/codex-handoffs/001-claim-intake/001-project-foundation.md`

## What was implemented

- A Python 3.11 `src`-layout package with explicit API, application, domain, and infrastructure
  boundaries. Each boundary contains current behavior; no empty business abstractions were added.
- `create_app(settings)` constructs an isolated FastAPI application. Settings can be injected by
  tests or loaded once from `CLAIMS_` environment variables.
- Lifespan startup changes only a process-local readiness state. Future PostgreSQL, object storage,
  queues, and workers are deliberately absent and are not reported as healthy.
- Liveness and readiness JSON contracts, including a deterministic 503 negative path.
- Correlation middleware accepts a tightly validated caller ID or generates a UUID-derived opaque
  ID. JSON access logs allowlist method, path, response status, duration, and correlation ID. They do
  not inspect or log bodies, authorization headers, environment values, or credentials.
- A lockfile, static quality gates, deterministic tests, pinned CI actions, and hardened local
  Compose definition.

## Actual execution flow

1. The process starts `uvicorn claims_foundation.main:app`.
2. Python imports `main.py`; `get_settings()` parses the environment and fails immediately on an
   unsupported declared value.
3. `create_app` configures JSON logging, creates the private `ReadinessState`, registers middleware
   and routes, and returns the ASGI callable.
4. Uvicorn sends ASGI lifespan startup. The lifespan function marks this instance ready.
5. For HTTP, Uvicorn translates the socket request to ASGI messages and calls FastAPI.
6. `CorrelationMiddleware` validates `X-Request-ID` or creates a safe ID without trusting arbitrary
   header text.
7. FastAPI matches `/health/live` or `/health/ready`. Readiness is injected from `app.state`, keeping
   route code independent of app construction.
8. The handler returns a typed `HealthResponse`; readiness sets status 503 when state is false.
9. Middleware adds `X-Request-ID` and emits one allowlisted JSON completion event. Uvicorn serializes
   the response to HTTP.
10. On shutdown, lifespan marks the state not ready before process exit.

The Python `async def` route cooperates with the event loop and is suitable for future non-blocking
I/O. It does not persist work, retry after a crash, provide a lease, or create a job queue. Those are
durability concerns and remain out of scope.

## Inputs, outputs, and failure cases

Example:

```text
GET /health/ready
X-Request-ID: learner-demo-1

HTTP/1.1 200 OK
X-Request-ID: learner-demo-1
{"status":"ready"}
```

Known and tested behavior:

- Before/after the ready lifecycle, readiness returns 503 and `{"status":"not_ready"}`.
- `CLAIMS_ENVIRONMENT=demo` raises a Pydantic validation error at startup; allowed values are
  `local`, `test`, `staging`, and `production`.
- Unsafe, overlong, whitespace-containing, or control-character request IDs are not reflected.
- Health responses contain one status field and no settings, secrets, or dependency inventory.

Debugging sequence:

1. Run `uv run pytest -vv` to identify the failing contract.
2. Run the server with `CLAIMS_LOG_LEVEL=DEBUG`; inspect JSON `event`, `correlation_id`, `path`, and
   status without adding bodies or headers to logs.
3. Reproduce with a fixed safe `X-Request-ID` and follow that ID through the response and log.
4. For startup failures, inspect the Pydantic error and the `CLAIMS_` variables. Do not print all
   environment variables because future deployments may contain secrets.
5. For readiness, inspect the lifespan transition; do not add fake checks for unimplemented systems.

## Security, reliability, and operational implications

Positive controls in this increment include fail-fast typed configuration, non-reflected unsafe
request IDs, metadata-only logs, non-root container UID, read-only container filesystem, dropped
capabilities, local-only port publication, locked Python packages, and immutable CI action SHAs.

This is not production-ready. There is no authentication, rate limiting, TLS termination, secret
manager, dependency or image scanning, SBOM/signing, immutable audit store, log shipping/redaction
review, metrics/tracing, SLO/alert/runbook, database, object storage, durable queue, backup, or
recovery mechanism. The readiness state is process-local and only represents startup in this
handoff. The uv source image is version-tagged but not digest-pinned; the Python runtime base is
digest-pinned. Base-image vulnerability review and refresh policy remain required.

## Verification record

The final observed command outputs are recorded in the approved handoff implementation report and
`docs/PROGRESS.md`. The first hosted run (`48098217628`) failed before quality commands because
`ubuntu-latest` selected Ubuntu 26.04 without the pinned Python 3.11.9 build. Pinning the runner to
Ubuntu 24.04 removed that moving-runner dependency; replacement run `48098604311` passed every
configured quality step. Docker evidence must remain “not run” until observed.

## Learner verification — still pending owner demonstration

The implementation provides evidence opportunities for C01.01–C01.06, C02.01, C02.07, C09.07,
C10.05, C14.02, C14.04, and C15.01. All learner statuses remain **N** until the owner demonstrates
understanding or independent modification; generated code is not mastery evidence.

Walkthrough questions:

1. Trace browser/HTTP → Uvicorn/ASGI → correlation middleware → FastAPI routing → injected readiness
   state → typed handler response → middleware/log → HTTP response.
2. Explain why liveness can be 200 while readiness is 503.
3. Explain how the app factory and settings injection make tests isolated.
4. Explain why `uv.lock` matters in addition to version constraints in `pyproject.toml`.
5. Explain why an async handler is not a durable background job.
6. Predict the result of `CLAIMS_ENVIRONMENT=demo` before running it, then explain the validation
   error without weakening the allowed values.

Independent exercise:

1. In a test, obtain `app.state.readiness`, call `mark_not_ready()`, and predict the response.
2. Run that one test and demonstrate the 503 contract.
3. Add or adjust an assertion that the body is exactly `{"status":"not_ready"}`.
4. Restore normal readiness and rerun the full suite.
5. Explain what additional real dependency would eventually belong in readiness and why it must not
   be claimed now.

Only after the owner performs and explains this work should learner evidence be recorded. Handoff
002 is not authorized by this implementation.
