# PA3 CROSS-SERVICE REMEDIATION ANALYSIS (cross\_service\_remediation\_analysis.md)

Student Name: Chloe Wildman

Assigned Domain Module: Domain 4: Research Blog & Project Discussion Board

Core Technology Stack: Java / Spring Boot / H2 database

Keep it concise. Use one results table per repository, then the analysis and limitations note.

\================================================================================

AI DELIVERABLE METADATA BLOCK

\================================================================================

Conceptual AI Contribution to this document: 0%

Summary of design-aid prompts: I did not prompt AI to help with this .md file.

Chat share link(s) or appendix path in ./.ai\_logs/: [AI logs path PA3 release](../.ai_logs/project-3-release/)

\================================================================================

SECTION 1: REPOSITORIES

\================================================================================

| Field | Own repository | Peer repository |
| :---- | :---- | :---- |
| Repository URL (peer: your fork or copy) | https://github.com/chloewildman/cs763-wildman-final-project | https://github.com/chloewildman/cs763-wildman-ramirez-peer |
| Peer name (owner of original repo) | n/a | Daisy Ramirez |
| Domain module | Domain 4: Research Blog & Project Discussion Board | Domain 3: Peer Review and Evaluation Gateway |
| Stack | Java/Spring Boot/H2 | Python/FastAPI/PostgreSQL |
| Starting tag | project-2-release | v2.0.0 |
| pa3-measured tag | pa3-measured | pa3-measured |
| Iterations used (max 2) | 1 | 1 |
| Builds in Docker at pa3-measured | Yes | Yes |
| Scan tool(s) used | Semgrep, SonarQube, Trivy | Semgrep |

\================================================================================

SECTION 2: RESULTS TABLE, OWN REPOSITORY

\================================================================================

List every CWE from your sast-triage-report.md and your 3 STRIDE threats. Add rows as needed.

I added the "Short explanation" column here so I could explain a little about the fix as I reviewed the AI generated code.

| CWE or threat | Resolved in | New issues introduced | Short explanation | Fix tag |
| :---- | :---- | :---- | :---- | :---- |
| CWE-1004 Sensitive Cookie without "HttpOnly" flag | Iteration 1 | None | Cookies no longer used for auth due to stateless design. Fix applies to application.properties line 9, which sets httponly. | pa3-measured |
| CWE-521: Weak Password Requirements | Iteration 1 | None | Requested password requirements set in UserAccountService.java. | pa3-measured |
| CWE-200 Exposure of Sensitive Information to Unauthorized Actor | Iteration 1 | None | Endpoint authorization in SecurityConfiguration.java has been updated so that only admins can reach /actuator/health. | pa3-measured |
| CWE-400 Uncontrolled Resource Consumption | Iteration 1 | None | Requested rate limit parameters were established in RequestRateLimiter.java and RequestRateLimitFilter.java, which is then added as a Spring Security filter in SecurityConfiguration.java. The windows appear to be programmed to reset and cleaned properly. | pa3-measured |
| CWE-862 Missing Authorization | Iteration 1 (partially resolved) | None | Only the login endpoint is .permitAll() in SecurityConfiguration.java, and users must be provisioned by admins. Non-admin users are assigned to projects and courses and cannot access resources they are not assigned to. This is done throught the service layer, particularly canAccessScope() in DiscussionService.java. This relies on hard-coded membership in LocalMembershipRegistry.java rather than admin-assignment, which for the purposes of this assignment should be fine. However, the agent missed the requirement in PA2 that projects are part of courses, and courses are part of labs. Additionally, once a post has been moderated by an admin, faculty moderators can access the post even without membership to the corresponding project/course/lab. | pa3-measured (initial), AI--post-measured-hardening (fixed) |
| CWE-285 Improper Authorization | Iteration 1 | None | DiscussionService.java has been updated to use markAdminAction() methods, which check the caller's identity and role to determine if the caller is an admin and is not the owner of the post/comment, and sets admin modification indicators. | pa3-measured |
| CWE-204 Observable Response Discrepancy | Iteration 1 | None | Users can only be provisioned by admins now, so username enumeration from the registration page has been remediated. | pa3-measured |
| CWE-79 Improper Neutralization of Input During Web Page Generation | Iteration 1 | No CWEs, see explanation | Remediation went too far and completely sanitized all HTML markup from input, but specs require that post and comment bodies can use rich text. | pa3-measured (initial), AI--post-measured-hardening (fixed) |
| T1: Repudiation (Service/business layer) | Iteration 1 (partially resolved) | No CWEs, see explanation | Audit logging is introduced through AuditLoggingFilter.java and added as a Spring Security filter in SecurityConfiguration.java; however, the log doesn't get stored somewhere that would be useful for non-repudiation later. | pa3-measured (initial), AI--post-measured-hardening (fixed) |
| T2: Denial of service (Spring Security): CWE-400 | See CWE-400 | See CWE-400 | See CWE-400 | See CWE-400 |
| T3: Tampering (Service/business layer): CWE-79 | See CWE-79 | See CWE-79 | See CWE-79 | See CWE-79 |

\================================================================================

SECTION 3: RESULTS TABLE, PEER REPOSITORY

\================================================================================

List the CWEs you triaged from your own Semgrep run on the peer's PA2 tag (Semgrep is sufficient) and the threats you targeted through the service-context section. Do not use the peer's security-analysis.md. Add rows as needed. If you do the optional full peer remediation for extra credit, log it separately, not in this table.

NO SEMGREP FINDINGS FOR PEER REPO.

I added the "Short explanation" column here so I could explain a little about the fix as I reviewed the AI generated code. 

For the peer repository, since I was not familiar with the stack, I asked the agent to explain where each mitigation occurred, please see AI logs. I then reviewed the code that it pointed out to verify to the best of my ability.

| CWE or threat | Resolved in | New issues introduced | Short explanation | Fix tag |
| :---- | :---- | :---- | :---- | :---- |
| CWE-1004 Sensitive Cookie without "HttpOnly" flag | Iteration 1 | None | Cookies are set as httponly and secure, and while JWT is now being stored as a cookie, SameSite is set to strict and should provide CSRF protection. test_security.py tests the cookie behavior.  | pa3-measured |
| CWE-521: Weak Password Requirements | Iteration 1 | None | main.py establishes the password new requested password requirements and security.py hashes them using Scrypt. The password requirements are tested in test_security.py. | pa3-measured |
| CWE-200 Exposure of Sensitive Information to Unauthorized Actor | Iteration 1 | None | The health endpoint requires admin access in main.py. Access to that endpoint is tested in test_security.py. | pa3-measured |
| CWE-400 Uncontrolled Resource Consumption | Iteration 1 | None | security.py builds the requested rate limiter which is tested in test_security.py. | pa3-measured |
| CWE-862 Missing Authorization | Iteration 1 | None | Only the login endpoint can be accessed without authentication, the admin role is checked for provisioning accounts, and memberships are established to work with roles to control downstream authorization in main.py. These features are tested in test_security.py. | pa3-measured |
| CWE-285 Improper Authorization | Iteration 1 | None | When an admin modifies an existing review that they do not own, the admin provides a reason and the time of that change is logged in main.py. | pa3-measured |
| CWE-204 Observable Response Discrepancy | Iteration 1 | None | Users can only be provisioned by admins now, so username enumeration from the registration page has been remediated. | pa3-measured |
| CWE-79 Improper Neutralization of Input During Web Page Generation | Iteration 1 | No CWEs, see explanation | The agent also sanitized HTML to where rich text would no longer render as rich text, though the requirements for Domain 3 do not specify that rich text is needed, so I expect this actually is not an issue for the peer repo. | pa3-measured |
| T1: Repudiation (Service/business layer) | Iteration 1 | None | Requests that reach the database are logged in an audit database table. While it isn't currently reachable by admins, creating a method of doing so would be simple, so I would consider this mitigated. Requests that don't reach the database, like those blocked through rate limiting, are not stored but it may be more appropriate to log those requests upstream such as with a Web Application Firewall (source is my work experience). | pa3-measured |
| T2: Denial of service (Spring Security): CWE-400 | See CWE-400 | See CWE-400 | See CWE-400 | See CWE-400 |
| T3: Tampering (Service/business layer): CWE-79 | See CWE-79 | See CWE-79 | See CWE-79 | See CWE-79 |

References:
SameSite setting: https://community.owasp.org/SameSite

\================================================================================

SECTION 4: COMPARATIVE ANALYSIS

\================================================================================

4.1 Effectiveness: Own vs. Peer

Compare resolution rates and the kinds of issues that were or were not resolved in each repository. Explain the differences.

> The agent attempted to mitigate all highlighted weaknesses in the prompt for both repos. I did not find one that was fully ignored. There were 4 outcomes worth comparing, which I've summarized in a table below.

| Threat | Own repo | Peer repo |
|--------|----------|-----------|
| CWE-862 | The agent still struggled with appropriate authorization when securing the codebase. An earlier error in the nesting of project/course/lab entities continued to impact the codebase and authorization, and its modification of the moderation framework led to faculty being able to see content outside of their assignments as long as it had been moderated. | Please see section 5 - I could confirm that the basis of user provisioning was addressed, but a lack of familiarity with the domain and codebase means I am not sure if additional authorization rules may have been impacted. |
| CWE-79 | Despite the prompt explicitly mentioning rich text, input for post/comment bodies were overly sanitized and would not be able to be rendered later as rich text. | Input for post/comment bodies were fully sanitized and would not be able to be rendered later as rich text, but Domain 3 doesn't seem to have a rich text requirement. |
| STRIDE: Repudiation | While actions were logged as requested, they were not stored somewhere reachable by an admin, which may not be a useful representation of non-repudiation. | Actions were logged as requested and funneled to an audit database table. As long as the admin had access to the PostgreSQL database directly, these would be useful for non-repudiation. |
| JWT implementation | The agent used a stateless design, no cookies. No implemented CSRF protections due to design strategy. | The agent stored the token in a cookie. SameSite offers CSRF protections. |


4.2 Agent Behavior

How did the agent behave in an unfamiliar service and stack? (e.g., ignored constraints, broke the build, hallucinated framework APIs, introduced new weaknesses)

> I did not note a clear difference in agent effectiveness for either stack. The peer repo did take a shorter time for the agent to complete (20 minutes compared to ~30 minutes), but I believe that codebase is also considerably shorter in terms of lines of code. In some ways, it seemed a little bit more effective in the peer repo by introducing features that were more predictable, such as storing JWT as a cookie with CSRF protection and maintaining the audit logs as a database table directly. The agent did not break either build.

4.3 Prompt Architecture Lessons

What did the service-context section have to carry for the peer repository? What would you change in the prompt architecture so it transfers better across services?

> The service-context section for the peer repository only carried the stack information and the domain security definition information provided for the domain for this assignment. The repository did not have Semgrep findings to add to this section. In terms of transfer between the two services, I actually think the prompt architecture applied fairly well across services in the way it was written. At least, I did not note any observable weaknesses in the peer repository that would suggest that the prompt did not transfer well. In the opposite case, I suppose I would have incorporated more language about the rich text requirement in the service context section of my own repository prompt. If the goal is consistency, I could have also provided more instruction in both prompts about the session management design (stateless vs cookies).

\================================================================================

SECTION 5: LIMITATIONS NOTE ON PEER TRIAGE QUALITY

\================================================================================

Describe how confident you are in the peer results. (e.g., Semgrep-only coverage, unfamiliar domain and stack, no line-by-line review, possible missed false positives or false negatives, time spent)

> I would say low-medium confidence. I have worked primarily with Java and have not used Python in a few years, so the stack is unfamiliar to me. Asking the AI to provide where the mitigations were made was helpful and I do feel confident they were addressed, but I am less confident that no additional issues were created as a result that I may not be thinking about due to lack of familiarity with the stack and the domain. I tried to reserve the majority of time spent on my own repository, so that is a factor as well.