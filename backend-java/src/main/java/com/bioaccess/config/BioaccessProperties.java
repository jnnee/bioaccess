package com.bioaccess.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "bioaccess")
public class BioaccessProperties {

    private final Verification verification = new Verification();
    private final Match match = new Match();
    private final Threshold threshold = new Threshold();

    public Verification getVerification() {
        return verification;
    }

    public Match getMatch() {
        return match;
    }

    public Threshold getThreshold() {
        return threshold;
    }

    public static class Verification {
        /** Seconds (aligned with legacy VERIFICATION_TIMEOUT_SECONDS). */
        private int timeoutSeconds = 20;

        public int getTimeoutSeconds() {
            return timeoutSeconds;
        }

        public void setTimeoutSeconds(int timeoutSeconds) {
            this.timeoutSeconds = timeoutSeconds;
        }
    }

    public static class Match {
        /** Users per Python batch_score call when scanning gallery from MySQL. */
        private int galleryBatchSize = 64;

        public int getGalleryBatchSize() {
            return galleryBatchSize;
        }

        public void setGalleryBatchSize(int galleryBatchSize) {
            this.galleryBatchSize = galleryBatchSize;
        }
    }

    public static class Threshold {
        /** Minimum cosine similarity to accept voice match (tune to your data). */
        private double voiceMinCosine = 0.18;
        private double faceMinCosine = 0.35;

        public double getVoiceMinCosine() {
            return voiceMinCosine;
        }

        public void setVoiceMinCosine(double voiceMinCosine) {
            this.voiceMinCosine = voiceMinCosine;
        }

        public double getFaceMinCosine() {
            return faceMinCosine;
        }

        public void setFaceMinCosine(double faceMinCosine) {
            this.faceMinCosine = faceMinCosine;
        }
    }
}
