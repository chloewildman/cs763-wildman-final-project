/* 
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java and RequestRateLimiterTests.java
- Manual API testing using Postman, see security_remediation_journal.md
*/
package edu.bu.met.wildmancs763.discussions.service;

import org.jsoup.Jsoup;
import org.jsoup.safety.Safelist;
import org.owasp.html.PolicyFactory;
import org.owasp.html.Sanitizers;
import org.springframework.stereotype.Component;

@Component
public class InputSanitizer {

    private static final PolicyFactory RICH_TEXT_POLICY =
            Sanitizers.BLOCKS.and(Sanitizers.FORMATTING).and(Sanitizers.LINKS);

    public String clean(String input) {
        return Jsoup.clean(input, Safelist.none()).trim();
    }

    public String cleanRichText(String input) {
        return RICH_TEXT_POLICY.sanitize(input).trim();
    }
}
