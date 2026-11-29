/* 
Architectural Header

Language stack: Java/Spring Boot
AI contribution: 100%
Human verification trails:
- Tests in DiscussionApiFunctionalTests.java and RequestRateLimiterTests.java
- Manual API testing using Postman, see security_remediation_journal.md
*/

package edu.bu.met.wildmancs763.discussions.domain;

import jakarta.persistence.CascadeType;
import jakarta.persistence.CollectionTable;
import jakarta.persistence.Column;
import jakarta.persistence.ElementCollection;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.OneToMany;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;
import jakarta.persistence.Lob;

import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "discussion_posts")
public class DiscussionPost {

    @Id
    @Column(nullable = false, updatable = false)
    private UUID id = UUID.randomUUID();

    @Column(nullable = false, length = 200)
    private String title;

    @Lob
    @Column(nullable = false)
    private String body;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private PostCategory category;

    @ElementCollection
    @CollectionTable(name = "discussion_post_tags", joinColumns = @JoinColumn(name = "post_id"))
    @Column(name = "tag", nullable = false, length = 50)
    private List<String> tags = new ArrayList<>();

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private ScopeType scopeType;

    @Column(nullable = false, length = 100)
    private String scopeId;

    @Column(nullable = false, length = 100)
    private String authorHandle;

    @Column(name = "owner_sub", length = 100)
    private String ownerSub;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private ModerationStatus moderationStatus = ModerationStatus.ACTIVE;

    @Column(name = "moderation_note", length = 2048)
    private String moderationNoteCiphertext;

    @Column(name = "moderated_by_sub", length = 100)
    private String moderatedBySub;

    @Column(name = "admin_modified")
    private Boolean adminModified = false;

    @Column(name = "admin_modified_by", length = 100)
    private String adminModifiedBy;

    @Column(nullable = false, updatable = false)
    private OffsetDateTime createdAt;

    @Column(nullable = false)
    private OffsetDateTime updatedAt;

    @OneToMany(mappedBy = "post", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<DiscussionComment> comments = new ArrayList<>();

    public DiscussionPost() {
    }

    @PrePersist
    void onCreate() {
        OffsetDateTime now = OffsetDateTime.now(ZoneOffset.UTC);
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    void onUpdate() {
        updatedAt = OffsetDateTime.now(ZoneOffset.UTC);
    }

    public UUID getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getBody() {
        return body;
    }

    public void setBody(String body) {
        this.body = body;
    }

    public PostCategory getCategory() {
        return category;
    }

    public void setCategory(PostCategory category) {
        this.category = category;
    }

    public List<String> getTags() {
        return tags;
    }

    public void setTags(List<String> tags) {
        this.tags = new ArrayList<>(tags);
    }

    public ScopeType getScopeType() {
        return scopeType;
    }

    public void setScopeType(ScopeType scopeType) {
        this.scopeType = scopeType;
    }

    public String getScopeId() {
        return scopeId;
    }

    public void setScopeId(String scopeId) {
        this.scopeId = scopeId;
    }

    public String getAuthorHandle() {
        return authorHandle;
    }

    public void setAuthorHandle(String authorHandle) {
        this.authorHandle = authorHandle;
    }

    public String getOwnerSub() {
        return ownerSub == null ? authorHandle : ownerSub;
    }

    public void setOwnerSub(String ownerSub) {
        this.ownerSub = ownerSub;
    }

    public ModerationStatus getModerationStatus() {
        return moderationStatus;
    }

    public void setModerationStatus(ModerationStatus moderationStatus) {
        this.moderationStatus = moderationStatus;
    }

    public String getModerationNoteCiphertext() {
        return moderationNoteCiphertext;
    }

    public void setModerationNoteCiphertext(String moderationNoteCiphertext) {
        this.moderationNoteCiphertext = moderationNoteCiphertext;
    }

    public String getModeratedBySub() {
        return moderatedBySub;
    }

    public void setModeratedBySub(String moderatedBySub) {
        this.moderatedBySub = moderatedBySub;
    }

    public boolean isAdminModified() {
        return Boolean.TRUE.equals(adminModified);
    }

    public void setAdminModified(boolean adminModified) {
        this.adminModified = adminModified;
    }

    public String getAdminModifiedBy() {
        return adminModifiedBy;
    }

    public void setAdminModifiedBy(String adminModifiedBy) {
        this.adminModifiedBy = adminModifiedBy;
    }

    public OffsetDateTime getCreatedAt() {
        return createdAt;
    }

    public OffsetDateTime getUpdatedAt() {
        return updatedAt;
    }
}
