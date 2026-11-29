/*
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java
*/
package edu.bu.met.wildmancs763.discussions.security;

import java.time.Instant;

public record AuditLogEntry(
        long sequence,
        String username,
        String action,
        String resourceId,
        String outcome,
        Instant timestamp) {
}
