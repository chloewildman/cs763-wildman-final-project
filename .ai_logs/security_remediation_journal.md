# PHASE 3 SECURITY REMEDIATION & AI TELEMETRY LOG

* **Student Name :** Chloe Wildman
* **Track A (Own Service):** Domain 4: Research Blog & Project Discussion Board 
* **Track B (Swapped Service):** Domain 3: Peer Review and Evaluation Gateway
* **AI Tools / Models Used (if changed from Phase 2):** Same as Phase 2  
* **Telemetry Log Files / Links:** `/.ai_logs/project-3-release`

---

* ### 1\. Defensive Architecture & Crypto Verification (How the Fixes Work)

*Briefly explain how your AI agent implemented your new security controls (asymmetric JWT signature verification, row-level BOLA checks, and input sanitization/database locks). Confirm how you manually verified that no hardcoded keys or weak algorithms were left behind.*

> **\[STUDENT EXPLANATION HERE\]**

> In PA2, while distracted by all posts/courses being accessible publicly (CWE-862), I missed that the AI agent did not respect the following note in the project specifications: "...a discussion board or announcement feed can be bound directly to a single specific Project ID, a broad Course ID (encompassing multiple student projects), or an entire overarching Research Lab ID." This bled into PA 3, and I finally noticed while completing Postman requests confirming CWE-862. 

---

### 2\. Manual Security Verification & Negative Testing Log

*\*Log the manual exploit re-tests (e.g., forged JWTs, cross-user BOLA attempts) and SAST re-scans you ran by hand to prove your Phase 2 CWEs are closed.\**

> I asked the agent to provide me a few tests to help get me started, please see AI logs. 

> CWE-1004 not testable, cookies not used (see remediation analysis template). 

> CWE-204 not testable, no registration endpoint, and login endpoint only checks JWT rather than username and password for compatibility with token issuer.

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