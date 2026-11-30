# Chloe Wildman CS763 Project 3 Assignment

## Contribution Header

### For README.md:
AI Contribution Weight: 60% ("Run and start testing PA3" section with postman examples, see AI logs)

Human Contribution: 40% (Deliverables section)

## Deliverables
- prompt-architecture.md
    - Test/production order listed here
    - You can find complete [own] and [peer] prompts in ./.ai_logs/
- secure-codebase/
    - The revised, security-hardened codebase
- Application-layer encryption of the designated sensitive field 
    - While not tested in manual Postman tests, a test is designed by the agent in DiscussionApiFunctionalTests.java
- JWT/authorization reference:
    -  Asymmetric JWT verification (https://www.geeksforgeeks.org/web-tech/json-web-token-jwt/ and https://github.com/schin8/cs763-mock-token-issuer)
        - mock_issuer.py 
            - Generates the key pair and the public JSON Web Key (JWK), then signs tokens with the private key on request. The public key is then available at the JSON Web Key Set (JWKS) url.
        - SecurityConfiguration.java
            - Line 57-88: Uses Spring Security's Nimbus decoder that allows RS256/ES256. This configures the issuer as specified in application.properties (line 13-15) and docker.compose.yml (line 12-21, 28-33). This JwtDecoder validates `aud` (audience - line 67), `iss` (identity of issuer - line 84), and `exp` (expiration - line 79) claims. It uses the JWKS url for the public key to verify the token signatures.
            - Line 91-96, 99-151: Authenticates identities using `sub` which represents the "principal" or entity the token is for (https://stackoverflow.com/questions/72518778/what-is-a-jwt-principal). 
            - Line 136-151: The JWT roles are used to configure Spring authorities (https://docs.spring.io/spring-security/reference/servlet/authorization/architecture.html).
        - To use it, the token is retrieved from the mock issuer tool (see Postman tests) and then sent with future requests as a bearer token.
    - Row-level authorization
        - As it relates directly to JWT, authorization is impacted by the `roles` claims. These roles are then used in:
            - DiscussionService.java
                - Line references aren't very effective for this particular file, but "caller" is referenced and passed throughout so that identity and the caller's role can be verified. That identity is used as an immutable representation of the user to also map onto local rules which correspond to row-level authorization (in LocalMembershipRegistry.java, see below).
            - ProvisionedUserFilter.java
                - Line 36-56: Checks caller identity to differentiate between admin and non-admin users so that password configuration is required before accessing other resources.
        - Not directly related to JWT, additional authorization rules are managed by local rules for project/course/lab belonging.
            - LocalMembershipRegistry.java - this file is hard-coded registration rules for the purposes of testing.
                - Line 22-29: Project/course/lab relationships are established.
                - Line 31-39: Membership of each fake user and project/course/lab is hard-coded.
                - Line 41-59: Used in DiscussionService.java to pass a caller to and check registration to that scope (project, course, lab) 
                - Line 61-82: Used in DiscussionService.java to pass a resource (such as post) to and check belonging in the given cateogy (project, course, lab)
- cross_service_remediation_analysis.md
    - Peer repository did not have Semgrep findings, so table is a reflection of code addressing CWEs/STRIDE from prompt.
- AI usage
    - The security-remediation-journal.md can be found in ./.ai_logs/
    - AI headers - applied AI headers to all source code EXCEPT source code in mock-token-issuer, as it is not mine.
    - As with PA2, both JSON files of agent use and images of the chat blocks can be found in project-3-release
- Pipeline logs can be found in ./pipeline logs/

I continued to use the agent to harden my own repository based on my findings from pa3-measured.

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