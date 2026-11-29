/*
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java
*/
package edu.bu.met.wildmancs763.discussions.security;

import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

@Component
public class AuditLogStore {

    private static final int MAX_ENTRIES = 10_000;

    private final Deque<AuditLogEntry> entries = new ArrayDeque<>();
    private long nextSequence = 1;

    public synchronized AuditLogEntry append(
            String username, String action, String resourceId, String outcome, Instant timestamp) {
        if (entries.size() == MAX_ENTRIES) {
            entries.removeFirst();
        }
        AuditLogEntry entry = new AuditLogEntry(
                nextSequence++, username, action, resourceId, outcome, timestamp);
        entries.addLast(entry);
        return entry;
    }

    public synchronized List<AuditLogEntry> readAll() {
        return List.copyOf(entries);
    }
}
