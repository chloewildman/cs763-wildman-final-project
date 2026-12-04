# DAST TELEMETRY & FUZZING MANIFEST

* **Student Name:** Chloe Wildman  
* **Assigned Domain & Stack:** Domain 4: Research Blog & Project Discussion Board |  Java / Spring Boot / H2 database 
* **DAST Tools Utilized:** OWASP ZAP v2.17.1 (API Scan Mode), custom AI-generated Python fuzzer

## AI Contribution Header
AI vs Human contribution to this document.

AI Contribution: 0%

Human Contribution: 100%

## 1\. Directory Contents

* `functional-zap-report.json` / `.html` — Full automated API scan against the Phase 2 container (`localhost:8001`). 
* `functional-zap-traffic.jsonl` — Raw output from all requests so that I could confirm authentication was retained throughout scan and was not impeding results (`localhost:8001`).   
* `functional-api-fuzz.jsonl` — Raw output from fuzzer (`localhost:8001`).  
* `secure-zap-report.json` / `.html` — Full automated API scan against the Phase 3 container (`localhost:8002`).  
* `secure-zap-traffic.jsonl` — Raw output from all requests so that I could confirm authentication was retained throughout scan and was not impeding results (`localhost:8002`).   
* `secure-api-fuzz.jsonl` — Raw output from fuzzer (`localhost:8002`).

## 2\. Scan Execution Parameters

* **OpenAPI/Swagger Definition Fed to Scanner:** `functional-openapi.json` and `secure-openapi.json`
* **Authentication Context Provided to Scanner:** `zap-auth.py` | Valid CSRF token for functional-codebase, valid JWT for secure-codebase 
* **Scan Policy / Intensity:** ` API Active Scan - High Strength, Default (Medium) Threshold`
