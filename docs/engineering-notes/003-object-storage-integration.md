# Handoff 003 — object storage integration

Date: 2026-12-12. Scope: approved handoff 003 only. No upload API, frontend, OCR,
malware scanner, event processing, or claim decision behavior is included.

## Provider and dependency decision

RustFS 1.0.7 was selected as the local server and is pinned by multi-platform image digest.
Upstream currently publishes signed releases, SBOM/provenance assets, an official non-root image,
an Apache-2.0 license, and an S3 compatibility matrix covering the behaviors required here:
presigned PUT, object versioning, checksums, range reads, IAM and CORS.

Primary sources:

- RustFS [release 1.0.7](https://github.com/rustfs/rustfs/releases/tag/1.0.7),
  [Apache-2.0 license](https://github.com/rustfs/rustfs/blob/1.0.7/LICENSE), and
  [S3 compatibility matrix](https://github.com/rustfs/rustfs/blob/1.0.7/docs/architecture/s3-compatibility-matrix.md).
- Official [Docker installation and non-root guidance](https://docs.rustfs.com/en/installation/container/docker)
  and [IAM semantics](https://docs.rustfs.com/en/security-compliance/iam).
- RustFS CLI v0.1.38 is pinned for IAM bootstrap; its repository is dual MIT/Apache-2.0.
- MinIO was not selected: its current community edition is source-only and its historical binaries
  are explicitly unmaintained. SeaweedFS remains a credible Apache-2.0 alternative but brings a
  broader distributed filesystem surface than this single-node slice needs.

The only runtime SDK added is `boto3==1.44.23`, with matching development type stubs. It provides
SigV4 presigning and the standard S3 operations while provider-specific types remain inside the
adapter. Exact transitive versions are locked in `uv.lock`.

## Boundaries and execution flow

`application/storage.py` owns `StoragePort` and `StorageRegistry`. Domain value objects validate
private quarantine keys, location IDs, SHA-256 values, immutable version identities, authorization
output and normalized safe errors. `infrastructure/storage/s3.py` is the only SDK adapter.

1. Server code creates a unique key under
   `quarantine/{tenant}/{claim}/{document-version}/{attempt}.suffix`.
2. The default registered adapter creates a short-lived PUT authorization for one bucket/key and
   signs the SHA-256 plus expected metadata. Signing uses the browser-reachable endpoint; service
   operations use the internal endpoint.
3. A later completion use case (out of scope here) calls `inspect_uploaded`. The adapter obtains the
   provider version ID, verifies size and signed metadata, then reads at most the declared bound and
   independently calculates SHA-256. ETag is never treated as SHA-256.
4. Only the exact `(location_id, key, version_id)` is accepted for later reads. A provider default
   change affects new objects only; `StorageRegistry.resolve` uses the persisted historical ID.
5. Readiness checks the default private bucket and requires versioning to remain enabled. Liveness
   remains independent. Database work and object I/O are separate; no transaction spans the network.

To add another adapter, implement `StoragePort`, normalize its errors, truthfully declare the four
required capabilities, register it from validated configuration in `factory.py`, and run the same
contract and provider behavior suite. No provider branching belongs in business logic.

## Schema and migration

Migration `0002_storage_location_binding` adds non-null `storage_location_id`, its format constraint,
and trigger protection once content is verified. Existing rows are marked `legacy-unbound`; this
does not guess their provider. Because that sentinel is not registered, reads fail closed until a
separately approved, verified migration binds them. Credentials, endpoints and bucket names are not
stored in document rows. A downgrade is for a disposable database, not production recovery.

## Local operation

Copy `.env.example` to `.env` and replace all four storage credential examples with unique local
values. Start the existing database/migration/API plus storage profile:

```powershell
docker compose --profile storage up --build
```

```bash
docker compose --profile storage up --build
```

The profile starts digest-pinned RustFS, creates the private `claims-quarantine` bucket, enables
versioning, public-access blocking and narrowly scoped CORS, then creates a bucket/prefix-scoped app
identity. Root credentials are bootstrap-only. Ports 5432, 8000 and 9000 bind to host loopback; the
RustFS console is disabled. Configuration changes require restart. Stop without deleting volumes:

```text
docker compose --profile storage down
```

Do not use `down -v`: both named volumes contain durable local database/object state.

## Failure and debugging guide

- `ready=503`, `live=200`: check DB revision, RustFS health, bucket access and enabled versioning.
  Correct the dependency and retry; readiness probes recover without restarting the app.
- Browser signature rejection: confirm the URL host is exactly the configured signing host and send
  every returned required header unchanged. Internal `rustfs:9000` URLs are not browser URLs.
- Integrity error: compare actual size, signed metadata and independently calculated SHA-256. Leave
  the object quarantined; do not mark the database version verified.
- Unknown location: restore the original registered binding or perform a separately approved copy,
  hash verification and atomic metadata migration. Changing the default is not migration.
- `NoSuchVersion`: do not fall back to latest. The exact immutable identity is required.
- Never log signed URLs, access keys, secret keys, raw object keys or SDK exception payloads.

## Security and operational limitations

Local HTTP is loopback-only but not TLS; production requires TLS, managed secrets/rotation, network
policy, encryption/key management, audit export, backup/restore, retention/legal hold and authorized
data review. Single-node RustFS and one volume are not highly available. Presigned URL expiry limits
new uses but is not proof of upload completion. Signed PUT does not enforce the declared byte size on
the tested provider; post-upload bounded size/hash verification is mandatory. CORS is browser policy,
not authorization. No general delete API exists. Quarantine release, malware scanning, reconciliation
and abandoned-upload cleanup remain future approved work.

## Verification record

- Local: locked dependency sync, Ruff lint/format, strict mypy, 19 focused unit/config/HTTP tests,
  offline Alembic SQL generation, `git diff --check`, and storage-profile Compose validation passed.
- Local real runtime: not run because Docker CLI/Compose exist but no Docker engine/Desktop is
  installed. No local image build, provider start, API identity, host probe, outage stop/start or
  shutdown evidence is claimed.
- Hosted GitHub Actions [run `48958671901`](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48958671901)
  passed locked sync, RustFS bucket/IAM bootstrap, Ruff, format, strict mypy, Alembic
  upgrade/check/downgrade/upgrade and all 32 PostgreSQL/storage tests in 3.80 seconds. The provider
  tests observed actual anonymous/IAM denials, signature/host/key/header/expiry rejection, narrow
  CORS, non-enforcement of declared PUT size, metadata/hash/bounded-read failures, exact version
  replay/replacement, invalid identities, outage and recovery. Earlier diagnostic runs and their
  corrections are retained in the handoff report.

## Learner exercise

Trace the returned signed PUT headers and predict which altered request fails. Upload synthetic bytes,
retain the first exact version ID, replay/replace the key, and prove the first bytes remain readable.
Then explain why switching the default adapter is configuration while moving historical objects is a
data migration requiring copy, verification and atomic rebinding. Learner status remains N until the
owner performs and explains this independently.
