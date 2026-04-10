package com.bioaccess.dto.user;

import jakarta.validation.constraints.NotBlank;

import java.util.List;

public class UserRequest {

    @NotBlank
    private String username;
    private List<Double> faceEmbedding;
    private List<Double> voiceEmbedding;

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