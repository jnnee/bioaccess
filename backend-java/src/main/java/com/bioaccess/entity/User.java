package com.bioaccess.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import java.util.List;

@Entity
@Table(name = "users")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 128)
    private String username;

    /**
     * Face embedding as JSON array of floats (dimension depends on ArcFace model).
     */
    @JdbcTypeCode(SqlTypes.JSON)
    private List<Double> faceEmbedding;

    /**
     * Voice embedding as JSON array of floats.
     */
    @JdbcTypeCode(SqlTypes.JSON)
    private List<Double> voiceEmbedding;

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public List<Double> getFaceEmbedding() {
        return faceEmbedding;
    }

    public void setFaceEmbedding(List<Double> faceEmbedding) {
        this.faceEmbedding = faceEmbedding;
    }

    public List<Double> getVoiceEmbedding() {
        return voiceEmbedding;
    }

    public void setVoiceEmbedding(List<Double> voiceEmbedding) {
        this.voiceEmbedding = voiceEmbedding;
    }
}