# Chloe Wildman CS763 Project 3 Assignment

## Contribution Header

### For README.md:
AI Contribution Weight: 60% ("Run and start testing PA3" section with postman examples, see AI logs)

Human Contribution: 40% (Deliverables section)

## Deliverables
- dast-scan-results/
    - See dast-scan-results/README.md
- exploit-validation-log.md
- Final-report.md
- Live demonstration: 
- AI usage log requirements
    - As with previous assignments, I've provided both JSON files and images of AI agent interactions in ./.ai_logs/project-4-release
    - I cannot add an AI contribution header to the openapi JSON files without making the file invalid, but both `functional-openapi.json` and `secure-openapi.json` are 100% AI generated. 

## Student Notes
Being unfamiliar with using ZAP in the container and designing openapi files, I used the AI agent to generate the necessary files. See AI logs.

The agent generated `ZAP_SCAN.md` after providing the `functional-openapi.json`, `secure-openapi.json`, and `zap-auth.py` files and confirming functionality of the scan.

AI generated code was not inherently trusted. When reviewing initial output, I noticed that it appeared authentication was not being preserved across the scan, and continued prompting the agent to correct the build to support the scan.

The secure scan has a number of 429 error codes due to the quick requests of ZAP and the built-in rate limiting -- in the interest of not modifying the code for previous assignments, I left this alone, but would likely reconfigure in the future to allow for the scan to bypass rate limits.