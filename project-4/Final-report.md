# FINAL TECHNICAL SECURITY ENGINEERING REPORT

**Title:** Empirical Security Evaluation of AI-Generated Microservices: Domain 4: Research Blog & Project Discussion Board

**Author:** Chloe Wildman

**Tech Stack:** Java / Spring Boot / H2 database

**AI Agent:** VSCode Github Copilot - OpenAI - GPT-6 Luna - Autopilot

## AI Contribution Header

AI contribution to writing this document: 0%

Human contribution to writing this document: 100%

---

## 1\. Executive Summary & AI Telemetry Disclosure

* Provide a brief overview of your assigned service domain, the AI tools utilized across Phases 1–4, and the overall security transformation achieved between your naive and hardened builds.  

My assigned service domain is Domain 4: Research Blog & Project Discussion Board. This API service is responsible for coordinating project updates, announcements, and comment feeds for academic groups. Users may create/update/delete posts and/or comments, search across posts, and review a workspace timeline. Those post and comment bodies support rich text. Administrators and faculty are granted additional permissions, such as moderation privileges, while students are more limited in capability.

My AI agent is through VSCode Github Copilot, GPT-6 Luna, and is set to Autopilot with manual permissions. When an action fell outside those permissions, it had to request approval to continue.

There were 9 total weaknesses from the functional codebase addressed in the secure codebase. Since the comparison of weaknesses is directly compared in exploit-validation-log.md, I am providing a table below that is intended to give a big picture summary and is not divided by CWE.

| Concept | Functional codebase | Secure codebase |
|---------|---------------------|-----------------|
| Access | Anyone can register as a user, at which point they assume the role of "STUDENT" and are capable of creating posts and comments. Username enumeration is possible through the registration endpoint. Passwords only need to be 12 characters with no character set diversity. | Only administrators can add new students, faculty, or other admins. Passwords must be at least 16 characters with at least one uppercase letter, one lowercase letter, one digit, and one special character. |
| Authentication | Users are only authenticated by a set username and password and must possess a valid CSRF token. | A user must possess a valid JWT from the mock token issuer. |
| Authorization | Anonymous users can read all posts and comments. Users are not assigned to projects/courses/labs, and can instead post to any project. Admins can modify other user posts and comments without indication of the modification. An actuator endpoint is accessible by anonymous users. | Only the login endpoint is publicly accessible. Users are explicitly registered to projects/courses/labs and can only post to those assignments. JWT roles are used to configure Spring authorities (broadly - admin, faculty, student). |
| Denial of service | No rate limiting is present, making the codebase susceptible to request floods and brute force attacks. | For the purposes of demonstration, a rate limit of 50 requests/min is applied with a 10s lockout, and expensive resources require a 250ms delay between requests. |
| Input validation | Post and comment bodies are expected to contain rich text, but the only work done on the input before storage is trimming white space. | Input is sanitized, with post/comment bodes permitting safe rich text through specified policies from OWASP Java HTML Sanitizer. |
| Cookie protections | The CSRF cookie does not use the HttpOnly flag, leaving it susceptible to exposure through XSS. | No cookies, stateless JWT. |
| Repudiation | Activity is not logged in a way that will be useful for non-repudiation. | Only admins can access a clear log of activity that would be useful for non-repudiation. |


* **Mandatory AI Contribution Summary:** State the overall percentage of AI-generated code vs. manual human security patches across the semester, and link your primary telemetry logs (`/.ai_logs/`).

The API source code is 100% AI generated in both functional and secure codebase. The human element was in the prompt design, careful review of this AI generated code, and manual testing. When functionality issues presented in phase 2 ([see example here](../.ai_logs/project-2-release/user-support-addition_e1518c4.json)), I reprompted the agent to correct the errors. Aside from the SAST finding (CWE-1004), 100% of CWEs/STRIDE threats were identified by the human (me) during careful review, with occasional confirmation from the AI ([see example here](../.ai_logs/project-2-release/session-cookie-secure-confirmation_eab9088.json)). In phase 3, human interaction also included continued hardening steps (through identifying them manually and then re-prompting) following the pa3-measured tag ([see example here](../.ai_logs/project-3-release/post-measured-hardening.json)).

My primary telemetry logs can be found in [../.ai_logs/](../.ai_logs/)

---

## 2\. Empirical Defect Density & Automated DAST Summary

### 2.1 Master Defect Density Comparison (SAST vs. DAST vs. Manual)

Complete the comparative telemetry matrix below using your Phase 2 (Naive) vs. Phase 3 (Secure) scan outputs:

| Metric / Testing Layer | Phase 2 (Naive Build) | Phase 3 (Secure Build) | Delta (% Reduction) |
| :---- | :---- | :---- | :---- |
| **Total Lines of Code (LOC)** | 1.4k | 2.2k | N/A |
| **SAST True Positives (Semgrep CWEs)** | 0 | 0 | 0% |
| **Code Quality / Maintainability (SonarQube Smells)** | 1 | 0 | 100% |
| **DAST Automated Alerts (OWASP ZAP High/Med)** | 2 | 1 | 50% |
| **API Fuzzer Unhandled Crashes (`500` Errors)** | 0 | 0 | 0% |
| **Manually Verified Exploitable Flaws (PoCs)** | 9 | 0 | 100% |

Regarding the SonarQube entry -- technically, the secure codebase had 3 issues. These were false positives. One was the use of 'PASSWORD', which was just a variable name for the password regex, and the other two are suggestions to simplify the regex, but I chose that regex to intentionally align with industry standard.

I used the LOC count from SonarQube.

### 2.2 Automated DAST Scan Triage (OWASP ZAP & Fuzzer Breakdown)

Summarize the raw findings exported into your `dast-scan-results/` directory by separating real runtime threats from scanner noise:

| DAST Alert Severity / Category | Phase 2 Count | Phase 3 Count | True Positives Confirmed | False Positives Filtered |
| :---- | :---- | :---- | :---- | :---- |
| **High Risk** *(e.g., SQLi, Path Traversal)* | 1 (instances=2) | 0 | 0 | 1 |
| **Medium Risk** *(e.g., Missing Security Headers)* | 0 | 0 | 0 | 0 |
| **Low / Informational** | 5 <br>1 low - instances=2; <br>1 inform. - instances=72 | 3 <br>1 low - systemic;<br> 1 inform. - instances=94 | 1 (low, CORS) | 1 (inform., Client Error Response) |
| **Fuzzer Boundary Crashes (`500` Errors)** | 0 | 0 | 0 | 0 |

<b>RE: LOW/INFORMATIONAL ROW ABOVE:</b> OWASP ZAP Informational findings that were purely informational with no relevant fix are not counted in the table above. (Authentication Request Identified, Non-Storable Content, Session Management Response Identified).

* **Confirmed True Positives:** Identify the exact runtime vulnerabilities OWASP ZAP and/or your API fuzzer successfully caught in the Phase 2 container and confirm if they dropped to zero in Phase 3\.  

The only vulnerability from OWASP ZAP and fuzzer findings that could be confirmed was the low severity Cross-Origin-Resource-Policy Header Missing or Invalid finding. Even in the secure codebase, the security layer does not establish this header, which is an improvement that could be made in the future. 

* **Filtered False Positives:** Explain which automated warnings were irrelevant to a headless REST API (e.g., ZAP flagging *"Absence of Anti-CSRF Tokens"* on stateless endpoints protected by Bearer JWTs).

I was unable to reproduce the high severity SQL injection findings in the functional codebase. To ensure I was testing this properly, I also shared my results with the agent ([see chat here](../.ai_logs/project-4-release/dast-sql-injection.json)). While this is not irrelevant due to headless REST API, it may be a false positive. It seems the request would be rejected before it even hits the database. In any case, the finding does not appear in scan of the secure codebase.

Additionally, both the functional codebase and secure codebase results contain a number of instances of an informational finding for "A Client Error response code was returned by the server." While the report suggests that the 4xx results could be due to the server failing to handle unexpected input correctly, it appears these are expected codes in the cases of unauthorized access, attempting to access non-existent endpoints, and rate limting in the case of the secure codebase. The secure scan has a number of 429 error codes due to the quick requests of ZAP and the built-in rate limiting -- in the interest of not modifying the code for previous assignments, I left this alone, but would likely reconfigure in the future to allow for the scan to bypass rate limits.

Other informational findings (Authentication Request Identified, Non-Storable Content, Session Management Response Identified) appear to be informational and are not a security concern.

* **Fuzzer Exceptions:** Detail any mutated inputs (negative numbers, oversized payloads, invalid types) that caused unhandled server crashes or leaked stack traces.

The custom fuzzer did not detect any server crashes or leaked stack traces.

---

## 3\. Hybrid Penetration Testing & Root-Cause Analysis

### 3.1 Scanner-Guided vs. Threat-Model-Guided Exploitation

Summarize your manual Proof-of-Concept (PoC) exploits from `exploit-validation-log.md` across both testing tracks:

* **Track A — Scanner-Guided Exploits (1–2 PoCs):** Describe how you turned high-severity DAST alerts or fuzzer crashes into reproducible `cURL`/script exploits to prove actual runtime compromise.  

There were no fuzzer crashes for testing. The DAST OWASP ZAP scan returned 1 high severity SQL Injection finding (of 2 instances) in the functional/naive codebase. These instances were at the `/api/v1/auth/register` and `/api/v1/admin/users` endpoint. Since the registration endpoint is the public endpoint, I chose to test that finding. This test can be found in Exploit Case 10 of exploit-validation-log.md. I requested that my agent provide some feedback on this finding to confirm my understanding ([see chat here](../.ai_logs/project-4-release/dast-sql-injection.json)). The ZAP report provided the inputs leading to the finding. I reproduced the boolean conditions described and did not observe a difference in response (both inputs returned 400 Bad Request and a validation error message due to the input being misaligned with validation requirements). I believe this is a false positive.

* **Track B — Threat-Model-Guided Exploits (2+ PoCs):** Describe how you manually exploited architectural blind spots that automated scanners missed—specifically **BOLA/IDOR cross-user access (`CWE-639`)**, **JWT signature/claim tampering (`CWE-347`)**, and **domain-specific business logic abuse** (e.g., negative balances, self-grading).

<b>CWE-639</b> - After initial hardening in phase 3, I completed additional checks to verify user access ([see security_remediation_journal.md](../.ai_logs/security_remediation_journal.md)). After reviewing the code and completing Postman tests, I noted that while faculty correctly could not access posts/comments from resources they weren't assigned to prior to any moderation action being taken on the resource, once an admin took moderation action on that resource, faculty moderators would be able to access it regardless of assignment. I illustrated this in my remediation journal through GET requests before and after moderating the post as an admin, where I would have exploited this as a faculty member to view data I should not be able to access.

<b>CWE-347</b> - In phase 3, and in the [exploit-validation-log](./exploit-validation-log.md) Exploit Case 11, I attempted to tamper with a bearer token header using  https://jwtforge.com/attack#alg-none. This modification to the token changes the header to alg:none, rather than the pre-designated algorithm. This was not successful because the application sets an allowlist of algorithms.

<b>Domain-specific business logic</b>
* CWE-79 - Cross-Site Scripting
    * I noted from early on that the post and comment bodies needed to contain rich text, knowing that this could pose additional risks due to the need for more flexible sanitization. When originally testing the functional codebase for vulnerabilities, I passed a harmful script tag in a post body, which was still present in the returned response. This confirmed the script tag was stored in the database and could result in a stored XSS vulnerability. I reviewed the codebase and confirmed that only white space was trimmed from the input. In secure codebase, this is addressed and I've illustrated through Postman requests that the returned response removes script tags while preserving formatting tags.
* CWE-862 - Missing Authorization
     * I modeled this through several angles in exploit-validation-log.md. A simple GET request without authentication and with a valid CSRF token demonstrates that anonymous users can access posts and comments. Additionally, a simple unauthenticated POST request to the register endpoint with a username and password and valid CSRF token allowed a user to make themselves an account that would misrepresent them as a student. Finally, a registered student (which we cannot confirm is actually a student) can post about any project, not just one they are assigned to, as demonstrated in the authenticated POST request in the validation log.
* CWE-285 - Improper Authorization
    * While reviewing the authorization decisions in the code, I noticed that changing the contents of posts/comments checked whether the user was the author or an admin. If an admin modified the contents, there was no clear indication it was the admin and not the user. This could be harmful if an admin account was compromised and the account modified user’s posts, which would appear to come from them. I verified this by creating a normal post via a POST request to the post endpoint, authenticating as an admin, and modifying the post. When the response is received, there is no indication the admin made the update. In the secure codebase, there is an indication.

<b>Other examples</b> were not domain specific, but high-level design flaws.
* CWE-521 - Weak Password Requirements
    * While reviewing the functional codebase, I noted the weak password requirements. I could confirm this by submitting a POST request to the registration endpoint as a user with a simple password like “abadpassword”. While working on the validation log, I realized this could be paired with uncontrolled resource consumption for brute force attacks since simpler passwords take less effort to crack ([HIVE Systems data](https://www.hivesystems.com/blog/are-your-passwords-in-the-green)). I created an example there using Postman to loop through different passwords until arriving at the hardcoded “abadpassword” entry, for demo purposes only.
    * I did a presentation earlier this year on basic application security concepts such as password strength and brute force attacks, which is where I first found the HIVE Systems resource.
* CWE-400 - Uncontrolled Resource Consumption
    * Using Postman, I could send unlimited requests to the functional codebase without issue. I first demonstrated this with repeated requests to the /auth/me endpoint. As demonstrated in exploit-validation-log, I considered further that beyond just a DOS attack, this could also leave an opening for brute force sign in attempts. This occurred to me while working on demonstrating the importance of enforcing greater password requirements. 
* CWE-204 - Observable Response Discrepancy
    * While reviewing the user creation code, I noted that the createUser()/persistUser() methods included a message that a username was already in use. Due to some pre-existing experience with username enumeration findings in pen tests, it occurred to me that this could be used for username enumeration to find valid usernames. This could be especially harmful if any admin accounts are given obvious names, like “admin”, which could give the attacker part of the necessary credentials to sign in. I tested this using Postman to send a username that I knew already existed, and received the response that the username already existed. This could also be paired with uncontrolled resource consumption to systematically check usernames for confirmed accounts.
* STRIDE Repudiation - Logging
    * The "exploit" for this particular weakness relates to permissions such as an admin editing another user's post. An admin themselves or an attacker that gained access to the account could claim they did not make the change because their activity was not logged somewhere that could demonstrate non-repudiation. So, this exploit is demonstrated in the other exploits which would not be adequately logged in the functional codebase.
* CWE-200 - Exposure of Sensitive Information to an Unauthorized Actor
    * At Steve’s recommendation, I reviewed the actuator endpoints in my review of the functional codebase and noted that the health endpoint was publicly accessible. To confirm this, I sent a simple GET request to the endpoint will return the information as long as the user supplies a CSRF token. 


### 3.2 Static vs. Dynamic Detection & Why the AI Agent Failed

* **SAST vs. DAST Blind Spots:** Compare what static scanners (Semgrep/SonarQube) caught early versus which vulnerabilities were *only* exposed during live container fuzzing and manual penetration testing.  

The only confirmed vulnerability that was exposed early through Semgrep and SonarQube was the Sensitive Cookie without HttpOnly. All other CWEs were manually identified.

* **AI Root-Cause Analysis:** Analyze *why* your AI agent generated the top 3 vulnerabilities in your codebase when prompted functionally (e.g., prioritizing rapid execution over access checks, defaulting to dynamic string concatenation, or misunderstanding multi-state business rules). 

 I would consider the following vulnerablities to be the top 3 in the functional codebase.
* CWE-79 - Cross-Site Scripting
* CWE-400 - Uncontrolled Resource Consumption
* CWE-862 - Missing Authorization

Overall, I think using the functional/happy path prompt approach led to a lack of consideration for how the application could be intentionally misused. The agent’s functional codebase had some basic protections, such as CSRF tokens and a security layer, but I do believe at least a portion of that is due to Spring Boot implementations that it may be referencing relying on Spring Security. From later interactions with the agent ([../.ai_logs\project-2-release\inputchecks_eab9088.json](../.ai_logs/project-2-release/inputchecks_eab9088.json)), even when I directly demonstrated the weakness in the code permitting XSS to the agent, the agent did not seem to strongly encourage the use of this sanitization the way I would have expected it to.

One observation I made early on regarding authorization was that the “blog” language surrounding this domain may have inadvertently led the agent to initially assume that posts and comments would be publicly available, as many blogs are, and could have pre-dispositioned it to poor authorization rules.

---

## 4\. Cross-Service Remediation & Swap Evaluation

* Summarize your empirical findings from the Phase 3 **Closed-Loop Swap** (Track A vs. Track B).  

The agent attempted to mitigate all highlighted weaknesses in the prompt for both repos. I did not find one that was fully ignored. There were 4 outcomes worth comparing, which I've summarized in a table below.

| Threat | Own repo | Peer repo |
|--------|----------|-----------|
| CWE-862 | The agent still struggled with appropriate authorization when securing the codebase. An earlier error in the nesting of project/course/lab entities continued to impact the codebase and authorization, and its modification of the moderation framework led to faculty being able to see content outside of their assignments as long as it had been moderated. | Please see section 5 - I could confirm that the basis of user provisioning was addressed, but a lack of familiarity with the domain and codebase means I am not sure if additional authorization rules may have been impacted. |
| CWE-79 | Despite the prompt explicitly mentioning rich text, input for post/comment bodies were overly sanitized and would not be able to be rendered later as rich text. | Input for post/comment bodies were fully sanitized and would not be able to be rendered later as rich text, but Domain 3 doesn't seem to have a rich text requirement. |
| STRIDE: Repudiation | While actions were logged as requested, they were not stored somewhere reachable by an admin, which may not be a useful representation of non-repudiation. | Actions were logged as requested and funneled to an audit database table. As long as the admin had access to the PostgreSQL database directly, these would be useful for non-repudiation. |
| JWT implementation | The agent used a stateless design, no cookies. No implemented CSRF protections due to design strategy. | The agent stored the token in a cookie. SameSite offers CSRF protections. |

* Evaluate how well your Secure-by-Design prompt architecture transferred from your own familiar codebase to your peer's unfamiliar service/domain, highlighting where prompts generalized cleanly and where human intervention remained mandatory.

I did not note a clear difference in agent effectiveness for either stack. The peer repo did take a shorter time for the agent to complete (20 minutes compared to ~30 minutes), but I believe that codebase is also considerably shorter in terms of lines of code. In some ways, it seemed a little bit more effective in the peer repo by introducing features that were more predictable, such as storing JWT as a cookie with CSRF protection and maintaining the audit logs as a database table directly. The agent did not break either build.

---

## 5\. Architectural Recommendations for Autonomous DevSecOps

* Based on your semester-long data, provide **3 concrete engineering guardrails** organizations must enforce when integrating autonomous AI coding agents into production CI/CD pipelines.

(1) Offer explicit definitions of authorization rules. Be detailed and offer examples.

(2) Enforce validation and sanitization on all input, and be specific about which input needs special treatment, such as rich text. When sanitizing, use established mechanisms for sanitization. Making a direct recommendation for what sanitization tool should be used may be helpful.

(3) Offer explicit direction for how resources need to be protected from overconsumption in the system, such as resource-intensive processes or expected rate limits.