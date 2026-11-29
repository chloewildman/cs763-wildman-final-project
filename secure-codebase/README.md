# Chloe Wildman CS763 Project 3 Assignment

## Contribution Header

### For README.md:
AI Contribution Weight: 50%

Human Contribution: 50%

Run instructions and initial requests come from guidance AI provided on getting the Postman tests started for this build (see AI logs).

## Deliverables
- prompt-architecture.md
    - find complete own and peer prompts in .ai_logs/
- secure-codebase/
- JWT/authorization reference:
    -  (recommended: note which one, 403 or 404, in your README).
- cross_service_remediation_analysis.md
- security-remediation-journal.md
- AI headers
    - Applied AI headers to all source code EXCEPT source code in mock-token-issuer, as it is not mine.
- AI usage (.ai_logs/)

## Run and start testing PA3

### 1. Start the app

With Docker Desktop running, open PowerShell in the repository root and run:

```powershell
$key = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($key)
$rng.Dispose()
$env:FIELD_ENCRYPTION_KEY = [Convert]::ToBase64String($key)

docker compose up --build
```

Keep that terminal open. The key is required at startup; retain the same key when restarting if you need to read previously encrypted data. The Compose configuration exposes port 8080 on your machine’s network interfaces, so use a trusted network.

### 2. Get an admin token in Postman

Create a request:

- **POST** `http://localhost:9000/token`
- Body → **raw** → **JSON**:

```json
{"sub":"admin","roles":"admin"}
```

Send it and copy the `access_token`. For the next request, select **Authorization → Bearer Token** and paste it.

### 3. Provision a test user

- **POST** `http://localhost:8080/api/v1/admin/users`
- Bearer token: the admin token
- Body → raw JSON:

```json
{"username":"alice","role":"STUDENT"}
```

Expected: **201 Created**. If Alice already exists, you may get **409 Conflict**.

### 4. Set Alice’s password

First, request another token from `POST http://localhost:9000/token`:

```json
{"sub":"alice","roles":"student"}
```

Use Alice’s token for:

- **PUT** `http://localhost:8080/api/v1/auth/password`
- Body → raw JSON:

```json
{"password":"Example-Password-123!"}
```

Expected: **204 No Content**. This password is for local testing; the mock issuer issues JWTs independently of it.

### 5. Try some API tests

Continue using Alice’s bearer token:

| Request | Expected |
|---|---|
| `GET http://localhost:8080/api/v1/auth/me` | **200**, with subject `alice` |
| `GET http://localhost:8080/api/v1/discussions/posts` | **200**, a list |
| Same GET without a token | **401 Unauthorized** |
| `POST http://localhost:8080/api/v1/admin/users` with Alice’s token | **403 Forbidden** |

To create a post, send **POST** `http://localhost:8080/api/v1/discussions/posts`:

```json
{
  "title": "First test post",
  "body": "Testing with Postman",
  "category": "PROJECT_UPDATE_BLOG",
  "tags": ["test"],
  "projectId": "project-42"
}
```

Expected: **201 Created**. Alice is configured as a member of `project-42`.

In Postman’s **Scripts → Post-response** tab, you can add an automated assertion to any request:

```javascript
pm.test("Returns expected status", function () {
    pm.response.to.have.status(201);
});
```

Change `201` to the expected status for that request. These are manual Postman checks; the Java test suite is separate. See the [mock-token-issuer README](./mock-token-issuer/README.md) for additional invalid-token tests.

### 6. Run Postman checks for the security fixes

Create a Postman environment with these variables:

| Variable | Value |
|---|---|
| `apiUrl` | `http://localhost:8080` |
| `issuerUrl` | `http://localhost:9000` |
| `adminToken`, `aliceToken`, `professorToken`, `labFacultyToken` | Set from the token responses below |
| `postId`, `restrictedPostId`, `commentId` | Set from the corresponding create responses |

#### Prepare the test accounts

Use the admin token to provision Alice and the two faculty accounts. If an account already exists, continue with it:

```http
POST {{apiUrl}}/api/v1/admin/users
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

```json
{"username":"professor1","role":"FACULTY_INSTRUCTOR"}
```

Repeat with `{"username":"alice","role":"STUDENT"}` and `{"username":"labfaculty","role":"FACULTY_INSTRUCTOR"}`.

Issue a token for each account with `POST {{issuerUrl}}/token` and raw JSON:

```json
{"sub":"professor1","roles":"faculty_instructor"}
```

Use the equivalent `student` role for Alice and `faculty_instructor` for `labfaculty`. In each token request's **Scripts → Post-response** tab, save the token:

```javascript
pm.environment.set("professorToken", pm.response.json().access_token);
```

Use `aliceToken`, `labFacultyToken`, or `professorToken` as appropriate in that script. Each non-admin account must also have a password set before accessing the API. Use its token with **PUT** `{{apiUrl}}/api/v1/auth/password` and body `{"password":"Example-Password-123!"}`. The password is only required by the API's provisioned-account check; the mock issuer does not authenticate it.

The local membership data assigns Alice to `project-42` and `project-99`, `professor1` to `course-9`/`lab-1`, and `labfaculty` to `lab-1` only. `project-42` is in `course-9`, which is in `lab-1`; `project-99` is in `course-10`, which is in `lab-2`.

#### Verify rich-text sanitization

With Alice's token, send **POST** `{{apiUrl}}/api/v1/discussions/posts`:

```json
{
  "title": "Rich-text test",
  "body": "<p>Safe <strong>formatting</strong></p><script>alert(1)</script><img src=x onerror=alert(1)>",
  "category": "PROJECT_UPDATE_BLOG",
  "tags": ["postman"],
  "projectId": "project-42"
}
```

Expect **201 Created**. Add this post-response script to save the ID and check the returned HTML:

```javascript
const post = pm.response.json();
pm.environment.set("postId", post.id);
pm.test("Keeps safe formatting and removes harmful markup", function () {
    pm.expect(post.body).to.include("<strong>formatting</strong>");
    pm.expect(post.body).not.to.include("<script");
    pm.expect(post.body).not.to.include("onerror");
});
```

Then send **POST** `{{apiUrl}}/api/v1/discussions/posts/{{postId}}/comments` with Alice's token:

```json
{"message":"<p>Safe <em>comment formatting</em></p><img src=x onerror=alert(1)>"}
```

Expect **201 Created** and verify the response retains `<em>comment formatting</em>` but contains neither `<img` nor `onerror`.

#### Verify hierarchy and faculty moderation boundaries

With `labFacultyToken`, request **GET** `{{apiUrl}}/api/v1/discussions/scopes/courses/course-9/timeline`. Expect **200 OK** and the `project-42` post in the returned list. The same token should also get **200 OK** from `/api/v1/discussions/scopes/labs/lab-1/timeline`. This verifies that lab membership flows down to courses and projects.

With Alice's token, send **POST** `{{apiUrl}}/api/v1/discussions/posts`:

```json
{
  "title": "Restricted scope test",
  "body": "Hidden-content access check",
  "category": "PROJECT_UPDATE_BLOG",
  "projectId": "project-99"
}
```

Save the returned ID as `restrictedPostId`. Add a comment with **POST** `{{apiUrl}}/api/v1/discussions/posts/{{restrictedPostId}}/comments` and body `{"message":"Hidden comment scope test"}`; save its returned ID as `commentId`. Then, using the admin token, hide the comment:

```http
PATCH {{apiUrl}}/api/v1/discussions/posts/{{restrictedPostId}}/comments/{{commentId}}/moderation
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

```json
{"status":"hidden_by_moderator","note":"Postman scope test"}
```

With `professorToken`, **GET** the hidden comment. Expect **404 Not Found** because `professor1` is not assigned to its course/lab. Repeat the GET with the admin token and expect **200 OK**. Now hide the post with **PATCH** `{{apiUrl}}/api/v1/discussions/posts/{{restrictedPostId}}/moderation` and the same JSON body. `professor1` should get **404** for the post; the admin should get **200**.

For comparison, hide the saved `project-42` post with the admin token. `professor1` should still get **200 OK** for that hidden post because it is within `course-9`.

#### Verify the admin-only audit endpoint

- **GET** `{{apiUrl}}/api/v1/admin/audit-logs` without a token: expect **401 Unauthorized**.
- The same GET with `aliceToken`: expect **403 Forbidden**.
- The same GET with `adminToken`: expect **200 OK** and entries containing `username`, `action`, `resourceId`, `outcome`, `timestamp`, and `sequence`.

The audit trail is held in process memory, is bounded, and clears when the server restarts. A retrieval request is recorded after its response, so it appears in the next audit-log response.

### 7. Helpful checks and shutdown

- The mock issuer health check is public at `GET {{issuerUrl}}/health`. The API actuator health endpoint is admin-only: `GET {{apiUrl}}/actuator/health`.
- The API rate limit is 50 requests per 60 seconds; timeline and search requests also have a 250 ms minimum interval. If you receive **429 Too Many Requests**, wait for the `Retry-After` period before continuing.
- Stop the services with **Ctrl+C** in the Compose terminal. Restart with the same `FIELD_ENCRYPTION_KEY` if you need to decrypt previously stored moderation notes. The audit trail resets on restart.
- To run the automated Java tests separately from Postman, use `mvn -f .\secure-codebase\pom.xml test` from the repository root with Maven and JDK 25 installed.