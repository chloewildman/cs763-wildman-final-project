/* 
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java and RequestRateLimiterTests.java
- Manual API testing using Postman, see security_remediation_journal.md
*/
package edu.bu.met.wildmancs763.discussions.service;

import edu.bu.met.wildmancs763.discussions.domain.ScopeType;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.Locale;
import java.util.Set;

@Component
public class LocalMembershipRegistry {

    private static final Map<String, String> PROJECT_COURSES = Map.of(
            "project-42", "course-9",
            "project-1", "course-9",
            "project-99", "course-10");

    private static final Map<String, String> COURSE_LABS = Map.of(
            "course-9", "lab-1",
            "course-10", "lab-2");

    private static final Map<ScopeType, Map<String, Set<String>>> MEMBERSHIPS = Map.of(
            ScopeType.PROJECT, Map.of(
                    "project-42", Set.of("alice", "bob", "richtext", "hierarchyowner"),
                    "project-1", Set.of("alice", "bob"),
                    "project-99", Set.of("alice", "moderationowner")),
            ScopeType.COURSE, Map.of(
                    "course-9", Set.of("alice", "bob", "professor1")),
            ScopeType.LAB, Map.of(
                    "lab-1", Set.of("alice", "bob", "professor1", "labfaculty")));

    public boolean isMember(ScopeType scopeType, String scopeId, String subject) {
        String normalizedScopeId = normalize(scopeId);
        if (MEMBERSHIPS.getOrDefault(scopeType, Map.of())
                .getOrDefault(normalizedScopeId, Set.of())
                .contains(subject)) {
            return true;
        }
        return switch (scopeType) {
            case PROJECT -> {
                String courseId = PROJECT_COURSES.get(normalizedScopeId);
                yield courseId != null && isMember(ScopeType.COURSE, courseId, subject);
            }
            case COURSE -> {
                String labId = COURSE_LABS.get(normalizedScopeId);
                yield labId != null && isMember(ScopeType.LAB, labId, subject);
            }
            case LAB -> false;
        };
    }

    public boolean isWithin(
            ScopeType containingType, String containingId, ScopeType candidateType, String candidateId) {
        String normalizedContainingId = normalize(containingId);
        String normalizedCandidateId = normalize(candidateId);
        if (containingType == candidateType) {
            return normalizedContainingId.equals(normalizedCandidateId);
        }
        return switch (containingType) {
            case PROJECT -> false;
            case COURSE -> candidateType == ScopeType.PROJECT
                    && normalizedContainingId.equals(PROJECT_COURSES.get(normalizedCandidateId));
            case LAB -> switch (candidateType) {
                case PROJECT -> {
                    String courseId = PROJECT_COURSES.get(normalizedCandidateId);
                    yield courseId != null
                            && normalizedContainingId.equals(COURSE_LABS.get(courseId));
                }
                case COURSE -> normalizedContainingId.equals(COURSE_LABS.get(normalizedCandidateId));
                case LAB -> false;
            };
        };
    }

    private String normalize(String scopeId) {
        return scopeId.toLowerCase(Locale.ROOT);
    }
}
