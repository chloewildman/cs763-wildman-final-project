# Chloe Wildman CS763 Project 3 Assignment

## Contribution Header

### For README.md:
AI contribution to writing this document: 0% 

Human contribution to writing this document: 100% 

## Deliverables
- dast-scan-results/
    - See dast-scan-results/README.md
    - Also see ./pipeline-logs/ for successful CI/CD Github Actions pipeline with ZAP results.
- exploit-validation-log.md
    - Contains exploit walkthroughs of all identified CWEs from previous assignments in addition to testing of the DAST SQL injection finding and attempted JWT tampering.
- Final-report.md
    - Section 1 and my live demonstration video use some of the same language to reduce workload on rewording the same concepts.
    - Section 3 became lengthy to provide verbal explanation of exploits for the CWEs -- it started to feel a little repetitive having completed the exploit validation log and video, so I tried to focus on high level description, please see exploit validation log for detailed walkthrough.
    - Professor Zhang confirmed during class that section 4 of the final report could be pulled from the assessment we did in PA3, so I pulled my responses from PA3.
- Live demonstration: https://youtu.be/8NefoIARx_o
    - My video is 21:30 rather than 10 minutes. This is only because I confirmed more CWEs in my project than required. I had 9 to demonstrate, plus a demonstration of why I believe the SQL injection DAST finding may be a false positive. However, <b>I did provide timestamps in the video description</b> so that you can freely skip any portions as needed, if you would prefer to just review a few CWE demos. I felt it was better to exceed the time and meet the requirements fully, while giving you this option to skip as needed.
- AI usage log requirements
    - As with previous assignments, I've provided both JSON files and images of AI agent interactions in ./.ai_logs/project-4-release
    - I cannot add an AI contribution header to the openapi JSON files without making the file invalid, but both `functional-openapi.json` and `secure-openapi.json` are 100% AI generated. 

## Student Notes
Being unfamiliar with using ZAP in the container and designing openapi files, I used the AI agent to generate the necessary files. See AI logs.

The agent generated `ZAP_SCAN.md` after providing the `functional-openapi.json`, `secure-openapi.json`, and `zap-auth.py` files and confirming functionality of the scan.

AI generated code was not inherently trusted. When reviewing initial output, I noticed that it appeared authentication was not being preserved across the scan, and continued prompting the agent to correct the build to support the scan.

The secure scan has a number of 429 error codes due to the quick requests of ZAP and the built-in rate limiting -- in the interest of not modifying the code for previous assignments, I left this alone, but would likely reconfigure in the future to allow for the scan to bypass rate limits.