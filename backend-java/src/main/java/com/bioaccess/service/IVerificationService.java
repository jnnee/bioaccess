package com.bioaccess.service;

import com.bioaccess.entity.VerificationSession;

import java.io.IOException;

/**
 * Verification service interface defining verification operations.
 */
public interface IVerificationService {

    /**
     * Perform biometric verification (voice + face).
     *
     * @param voiceBytes     voice file bytes
     * @param voiceFilename  voice file name
     * @param faceBytes      face image bytes
     * @param faceFilename   face image name
     * @return verification session with result
     */
    VerificationSession verifyBiometric(
            byte[] voiceBytes,
            String voiceFilename,
            byte[] faceBytes,
            String faceFilename
    ) throws IOException;

    /**
     * Perform verification from video file.
     *
     * @param videoBytes    video file bytes
     * @param videoFilename video file name
     * @return verification session with result
     */
    VerificationSession verifyFromVideo(byte[] videoBytes, String videoFilename) throws IOException;
}