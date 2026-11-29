/* 
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java and RequestRateLimiterTests.java
- Manual API testing using Postman, see security_remediation_journal.md
*/

package edu.bu.met.wildmancs763.discussions.domain;

public enum UserRole {
    STUDENT,
    STUDENT_PEER,
    FACULTY_INSTRUCTOR,
    FACULTY,
    ADMIN
}
