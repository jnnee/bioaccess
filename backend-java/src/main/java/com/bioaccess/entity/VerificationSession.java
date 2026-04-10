package com.bioaccess.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.time.Instant;

@Entity
@Table(name = "verification_sessions")
public class VerificationSession {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 32)
    private VerificationStatus status = VerificationStatus.OPEN;

    @Column(length = 128)
    private String voiceMatchedUsername;

    @Column(length = 128)
    private String faceMatchedUsername;

    private Double voiceScore;
    private Double faceScore;

    @Column(length = 2000)
    private String detailMessage;

    @Column(nullable = false)
    private Instant createdAt = Instant.now();

    private Instant expiresAt;

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public VerificationStatus getStatus() {
        return status;
    }

    public void setStatus(VerificationStatus status) {
        this.status = status;
    }

    public String getVoiceMatchedUsername() {
        return voiceMatchedUsername;
    }

    public void setVoiceMatchedUsername(String voiceMatchedUsername) {
        this.voiceMatchedUsername = voiceMatchedUsername;
    }

    public String getFaceMatchedUsername() {
        return faceMatchedUsername;
    }

    public void setFaceMatchedUsername(String faceMatchedUsername) {
        this.faceMatchedUsername = faceMatchedUsername;
    }

    public Double getVoiceScore() {
        return voiceScore;
    }

    public void setVoiceScore(Double voiceScore) {
        this.voiceScore = voiceScore;
    }

    public Double getFaceScore() {
        return faceScore;
    }

    public void setFaceScore(Double faceScore) {
        this.faceScore = faceScore;
    }

    public String getDetailMessage() {
        return detailMessage;
    }

    public void setDetailMessage(String detailMessage) {
        this.detailMessage = detailMessage;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(Instant createdAt) {
        this.createdAt = createdAt;
    }

    public Instant getExpiresAt() {
        return expiresAt;
    }

    public void setExpiresAt(Instant expiresAt) {
        this.expiresAt = expiresAt;
    }
}