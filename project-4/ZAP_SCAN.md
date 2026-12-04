# OWASP ZAP API scans

## AI Contribution Header
AI Contribution: 100%

Human Contribution: 0%

## Summary
The API definitions are `functional-openapi.json` and `secure-openapi.json`.
The Compose profile starts isolated scan targets; it does not scan or modify the
normal application data volumes. The normal host ports are `8001` for the
functional API and `8002` for the secure API.

## Run both scans locally (PowerShell)

The secure application requires a Base64-encoded AES-256 field key. The
functional scan target requires a bootstrap administrator. Use temporary local
values rather than committing them:

```powershell
$bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$env:FIELD_ENCRYPTION_KEY = [Convert]::ToBase64String($bytes)
$env:FUNCTIONAL_BOOTSTRAP_ADMIN_USERNAME = "zapscanadmin"
$env:FUNCTIONAL_BOOTSTRAP_ADMIN_PASSWORD = "ZAPscan-1-LocalOnly!"

docker compose --profile zap up -d --build mock-token-issuer functional-codebase-zap secure-codebase-zap
docker compose --profile zap run --rm zap-functional-scan
docker compose --profile zap run --rm zap-secure-scan
docker compose --profile zap down
```

The generated reports are `functional-zap-report.html` / `.json` and
`secure-zap-report.html` / `.json` in this directory. The scan hook
(`zap-auth.py`) waits for each API, verifies authentication, seeds one
disposable post and comment, and rewrites a temporary copy of the OpenAPI
definition with their real IDs. It fails the scan early if authentication or
CSRF validation does not work. The temporary scan databases are discarded
when the scan containers stop.

Each scan also writes `functional-zap-traffic.jsonl` or
`secure-zap-traffic.jsonl`. Each JSON Lines record represents one HTTP message
in ZAP's target-filtered history and includes its method, URL, response code
(or `null` if there was no response), timestamp, and ZAP history IDs. Request
and response headers/bodies are deliberately excluded, so cookies, JWT/CSRF
headers, and payload bodies are not recorded. URLs and query strings are
retained to identify the requests. This is a request/response transaction log,
not a list of ZAP rule names; a single scan check may generate multiple
requests. The CI artifact contains these logs along with the reports.

## Fuzzing

ZAP API Scan runs the API-tuned Active Scanner, which sends attack payloads as
part of its scan. The separate ZAP Fuzzer add-on is included in the stable ZAP
image but is a manual request-fuzzing tool; API Scan does not automatically run
it as a headless scan phase. To provide repeatable assignment results, the scan
hook runs a separate, bounded API crash/leak fuzzer before the active scan.
Requests run directly from the ZAP scan container to the isolated Compose
target so transport failures and response bodies can be inspected without
involving the scanner's request wrapper. It first verifies the same functional
session or secure JWT against `/api/v1/auth/me`.

The bounded corpus checks null, missing, wrong-type, nested-object, and
array-shaped values; values beyond documented title, body, and comment length
limits; an invalid category; and malformed UUIDs. It targets only the isolated
Compose scan services and uses the dynamically seeded post for comment cases.
After each mutation it probes the authenticated `/api/v1/auth/me` endpoint up
to three times, recording status codes and transport-error types to identify
unavailable or recovering services. HTTP 5xx responses, no response, or a
failed/interrupted health probe are reported as suspected crash signals; these
signals indicate a failure worth investigating, not proof of a process crash.

The fuzzer also inspects a bounded portion of each response body for Java
stack-frame, exception-chain, and Spring `trace` field signatures. It records
only signature names and a detection flag; response bodies and authentication
headers are never written to disk. A failure writes the JSONL records and
summary first, then fails the hook so CI surfaces the finding. Results are
written to `dast-scan-results/functional-api-fuzz.jsonl` and
`secure-api-fuzz.jsonl`, with corresponding `*-summary.json` files. Summaries
include planned/executed/skipped case counts, status counts, suspected crash
cases, stack-trace leak cases, and health-probe failures. The JSONL output and
summaries are uploaded as CI artifacts alongside the existing ZAP reports and
traffic logs.

## Authentication

- **Functional:** the hook logs in with the bootstrap admin credentials. It
  first fetches `GET /api/v1/auth/csrf`, sends the returned token in
  `X-XSRF-TOKEN` along with the `XSRF-TOKEN` cookie to log in, then fetches a
  fresh CSRF token after login. ZAP receives the authenticated `JSESSIONID`
  and matching CSRF cookie/header. The hook verifies login with the configured
  credentials. Login and logout are omitted from the temporary OpenAPI input:
  the sample login request would use dummy data, while logout would invalidate
  the scan session. The checked-in definition still documents both endpoints.
- **Secure:** the hook requests an administrator token from
  `POST http://mock-token-issuer:9000/token`, then checks it against
  `GET /api/v1/auth/me` before adding the Bearer token to ZAP requests. The
  claims use the configured issuer (`http://localhost:9000`), audience
  (`cs763-api`), `sub=zap-admin`, and `roles=admin`. The secure API's
  `/api/v1/auth/login` endpoint validates a supplied JWT; it does not issue one.

## Manual ID / host URL values

The Compose scans set all values automatically. If importing a definition into
host-run ZAP instead, set `servers[0].url` to `http://localhost:8001` in the
functional definition or `http://localhost:8002` in the secure definition.
Replace the placeholder examples in each file's `components.parameters`:

- `PostId` example: the UUID returned by `POST /api/v1/discussions/posts`.
- `CommentId` example: the UUID returned by
  `POST /api/v1/discussions/posts/{postId}/comments`.
- `ScopeId` example: the `projectId`, `courseId`, or `labId` used when creating
  the post; the example `ScopeType` is `projects`.

The parameter examples are the single source for each repeated path ID in a
manual OpenAPI import. `postId` and `commentId` must refer to existing records;
otherwise ZAP will scan the route but the API will return `404`. Active scans
can create, update, and delete records, so use disposable test data when
scanning a manually started application.

The `zap-api-scan` CI job runs both scans using these Compose services and
uploads their reports as the `zap-api-scan-reports` workflow artifact.
