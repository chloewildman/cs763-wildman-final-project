/*
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java
*/
package edu.bu.met.wildmancs763.discussions.api;

import edu.bu.met.wildmancs763.discussions.security.AuditLogEntry;
import edu.bu.met.wildmancs763.discussions.security.AuditLogStore;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/admin/audit-logs")
public class AdminAuditLogController {

    private final AuditLogStore auditLogStore;

    public AdminAuditLogController(AuditLogStore auditLogStore) {
        this.auditLogStore = auditLogStore;
    }

    @GetMapping
    public List<AuditLogEntry> listAuditLogs() {
        return auditLogStore.readAll();
    }
}
