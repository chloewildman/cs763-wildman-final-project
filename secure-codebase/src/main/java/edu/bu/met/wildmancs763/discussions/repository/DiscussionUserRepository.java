/* 
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java and RequestRateLimiterTests.java
- Manual API testing using Postman, see security_remediation_journal.md
*/

package edu.bu.met.wildmancs763.discussions.repository;

import edu.bu.met.wildmancs763.discussions.domain.DiscussionUser;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.UUID;

public interface DiscussionUserRepository extends JpaRepository<DiscussionUser, UUID> {

    Optional<DiscussionUser> findByUsername(String username);

    boolean existsByUsername(String username);
}
