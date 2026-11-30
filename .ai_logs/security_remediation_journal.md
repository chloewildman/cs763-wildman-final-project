# PHASE 3 SECURITY REMEDIATION & AI TELEMETRY LOG

* **Student Name :** Chloe Wildman
* **Track A (Own Service):** Domain 4: Research Blog & Project Discussion Board 
* **Track B (Swapped Service):** Domain 3: Peer Review and Evaluation Gateway
* **AI Tools / Models Used (if changed from Phase 2):** Same as Phase 2  
* **Telemetry Log Files / Links:** `/.ai_logs/project-3-release`

---

* ### 1\. Defensive Architecture & Crypto Verification (How the Fixes Work)

*Briefly explain how your AI agent implemented your new security controls (asymmetric JWT signature verification, row-level BOLA checks, and input sanitization/database locks). Confirm how you manually verified that no hardcoded keys or weak algorithms were left behind.*
#### Asymmetric JWT signature verification
(also in README)
-  Asymmetric JWT verification (https://www.geeksforgeeks.org/web-tech/json-web-token-jwt/ and https://github.com/schin8/cs763-mock-token-issuer)
    - mock_issuer.py 
        - Generates the key pair and the public JSON Web Key (JWK), then signs tokens with the private key on request. The public key is then available at the JSON Web Key Set (JWKS) url.
    - SecurityConfiguration.java
        - Line 57-88: Uses Spring Security's Nimbus decoder that allows RS256/ES256. This configures the issuer as specified in application.properties (line 13-15) and docker.compose.yml (line 12-21, 28-33). This JwtDecoder validates `aud` (audience - line 67), `iss` (identity of issuer - line 84), and `exp` (expiration - line 79) claims. It uses the JWKS url for the public key to verify the token signatures.
        - Line 91-96, 99-151: Authenticates identities using `sub` which represents the "principal" or entity the token is for (https://stackoverflow.com/questions/72518778/what-is-a-jwt-principal). 
        - Line 136-151: The JWT roles are used to configure Spring authorities (https://docs.spring.io/spring-security/reference/servlet/authorization/architecture.html).
    - To use it, the token is retrieved from the mock issuer tool (see Postman tests) and then sent with future requests as a bearer token.

#### Row-level authorization checks
(also in README)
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

In PA2, while distracted by all posts/courses being accessible publicly (CWE-862), I missed that the AI agent did not respect the following note in the project specifications: "...a discussion board or announcement feed can be bound directly to a single specific Project ID, a broad Course ID (encompassing multiple student projects), or an entire overarching Research Lab ID." This bled into PA 3, and I finally noticed while completing Postman requests confirming CWE-862 and attempted to fix it in the post-measured hardening tag. 

#### Input sanitization
InputSanitizer.java sets up two possible sanitization policies. One is for fields which are not expected to retain HTML markup, while the other retains harmless HTML markup for rich text fields (after post-measured hardening was completed). The clean() method is used for input other than post/comment bodies, and cleanRichText() is used for post/comment bodies.

#### Application-layer encryption
The agent designed FieldEncryptionService.java to encrypt and decrypt the moderation note using AES-256 throughout DiscussionService.java. FIELD_ENCRYPTION_KEY is only in env.example as an example, .env is in gitignore, and FIELD_ENCRYPTION_KEY must be set as an environment variable before running the service (see README running instructions). 

#### Hardcoded keys/weak algorithms
In the line-by-line review of my code, I did not note any hardcoded keys or weak algorithms. The JWT configuration has an allowlist of RS256 and ES256, and keys are added to gitignore, so they are not tracked.

---

### 2\. Manual Security Verification & Negative Testing Log

*\*Log the manual exploit re-tests (e.g., forged JWTs, cross-user BOLA attempts) and SAST re-scans you ran by hand to prove your Phase 2 CWEs are closed.\**

I asked the agent to provide me a few tests to help get me started, please see AI logs. 

CWE-1004 not testable, cookies not used (see remediation analysis template). 

CWE-204 not testable, no registration endpoint, and login endpoint only checks JWT rather than username and password for compatibility with token issuer.

---

| Date | Target Endpoint / CWE | Negative Test / Re-Scan Method | Verified Outcome |
| :---- | :---- | :---- | :---- |
| *\[2026-11-27\]* | *`Semgrep, Trivy, & SonarQube`* | *Ran full CI/CD pipeline on secure code.* | *Investigated findings and reported in promt-architecture-template.md* |
| *\[2026-11-29\]* | *`POST /token` with sub = admin and roles = admin* | *Retrieved admin bearer token - for testing only* | *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`POST /admin/users`* | *With admin bearer token, created test user Alice* | *Succeeded (`201 Created`)* |
| *\[2026-11-29\]* | *`POST /token` with sub = alice and roles = student* | *Retrieved Alice bearer token* | *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`PUT /auth/password` (CWE-521)* | *Set Alice's password as a weak password (`password123`)* | *Blocked (`400 Bad Request`) with response: password must be 16 to 72 characters and include uppercase, lowercase, a digit, and an allowed special character* |
| *\[2026-11-29\]* | *`PUT /auth/password` (CWE-521)* | *Set Alice's password as password that meets requirements (`BetterPassword123!`)* | *Succeeded (`204 No Content`)* |
| *\[2026-11-29\]* | *`GET /auth/me`* | *Check current user auth and JWT status with Alice's bearer token* | *Succeeded (`200 OK`) and returned subject = "alice" and roles "r_bearer" and "student"* |
| *\[2026-11-29\]* | *`GET /discussions/posts`* | *Check returned post list while authenticated* | *Succeeded (`200 OK`) but empty list* |
| *\[2026-11-29\]* | *`GET /discussions/posts`* | *Check returned post list with bearer token removed* | *Blocked (`401 Unauthorized`)* |
| *\[2026-11-29\]* | *`POST /admin/users` (CWE-862)* | *Try to create a user with Alice's bearer token (non-admin)* | *Blocked (`403 Forbidden`)* |
| *\[2026-11-29\]* | *`POST /discussions/posts` (CWE-79)* | *Try to create a post with script tags in the body* | *Succeeded (`201 Created`) but body had script tags removed. In this post, the adminModified value is false and the adminModifiedBy value is null.* |
| *\[2026-11-29\]* | *`PUT discussions/posts/{postId}` (CWE-285)* | *Modify the existing post by another user with admin token* | *Succeeded (`200 OK`), adminModified is now true and adminModifiedBy is admin.* |
| *\[2026-11-29\]* | *`GET actuator/health` (CWE-200)* | *Access the actuator health endpoint as admin* | *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`GET actuator/health` (CWE-200)* | *Access the actuator health endpoint as alice* | *Blocked (`403 Forbidden`)* |
| *\[2026-11-29\]* | *`GET actuator/health` (CWE-200)* | *Access the actuator health endpoint with no token* | *Blocked (`401 Unauthorized`)* |
| *\[2026-11-29\]* | *`GET /auth/me` (CWE-400)* | *Flood endpoint with requests to hit rate limit (sent 51 requests) using Postman Run* | *Blocked (`429 Too Many Requests`) on final 51st run* |
| *\[2026-11-29\]* | *`GET /discussions/posts/{postId}` (CWE-862)* | *Try to access a post in a course/project a student is not assigned to (created newuser for this)* | *Blocked (`404 Not Found`)* |
| *\[2026-11-29\]* | *`POST /admin/users`* | *Created faculty member (professor1)* | *Succeeded (`201 Created`)* |
| *\[2026-11-29\]* | *`PUT /auth/password`* | *Set faculty password* | *Succeeded (`204 No Content`)* |
| *\[2026-11-29\]* | *`GET /discussions/posts/{postId}` (CWE-862)* | *Access post as faculty with no membership access* | *Blocked (`404 Not Found`)* |
| *\[2026-11-29\]* | *`PATCH /discussions/posts/{postId}/moderation` (CWE-862)* | *Moderate post as faculty with no membership access* | *Blocked (`404 Not Found`)* |
| *\[2026-11-29\]* | *`PATCH /discussions/posts/{postId}/moderation` (CWE-862)* | *Moderate post as admin (CWE-862)* | *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`GET /discussions/posts/{postId}` (CWE-862)* | *Access post as faculty with no membership access now that status is hidden_by_moderator* | *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *Monitored docker logs (STRIDE - Repudiation)* | *Monitored docker logs while sending above requests to confirm information was logged as requested* | *Succeeded* |
| *\[2026-11-29\]* | *JWT Security Test `POST /admin/users`* | *Attempted to use forged alg:none header (https://jwtforge.com/attack#alg-none) which I believe was not possible due to algorithm allowlist in SecurityConfiguration.java* | *Blocked `401 Unauthorized`* |


<b>POST-MEASURED HARDENING</b>
-
| Date | Target Endpoint / CWE | Negative Test / Re-Scan Method | Verified Outcome |
| :---- | :---- | :---- | :---- |
| *\[2026-11-29\]* | *`POST /discussions/posts` (CWE-79)* | *Created a post with both harmless and harmful HTML markup* |  *Succeeded (`201 Created`) script tags and harmful image tag are sanitized and only generic formatting tags remain.* |
| *\[2026-11-29\]* | *`POST /discussions/posts` (CWE-862)* | *Create post under project 99* |  *Succeeded (`201 Created`)* |
| *\[2026-11-29\]* | *`POST /discussions/posts/{postId}/moderation` (CWE-862)* | *Admin hides post for project 99* |  *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`GET /discussions/posts/{postId}` (CWE-862)* | *Access post as faculty with no membership access now that status is hidden_by_moderator* |  *Blocked (`404 Not Found`)* |
| *\[2026-11-29\]* | *`GET /admin/audit-logs` (STRIDE - Repudiation)* | *Access audit logs as admin* |  *Succeeded (`200 OK`)* |
| *\[2026-11-29\]* | *`GET /admin/audit-logs` (STRIDE - Repudiation)* | *Access audit logs as authenticated non-admin* |  *Blocked (`403 Forbidden`)* |
| *\[2026-11-29\]* | *`GET /admin/audit-logs` (STRIDE - Repudiation)* | *Access audit logs as anonymous* |  *Blocked (`401 Unauthorized`)* |

&nbsp;