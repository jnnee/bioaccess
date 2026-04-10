package com.bioaccess.service;

import com.bioaccess.entity.User;

import java.io.IOException;

/**
 * Enrollment workflow service interface defining the enrollment orchestration operations.
 */
public interface IEnrollmentWorkflowService {

    /**
     * Perform the complete enrollment workflow (voice + face inference → DB + storage).
     *
     * @param jobId          enrollment job ID
     * @param username      username
     * @param voiceBytes    voice file bytes
     * @param voiceFilename voice file name
     * @param faceBytes     face image bytes
     * @param faceFilename  face image name
     * @return created user
     * @throws IOException if enrollment fails
     */
    User enroll(
            Long jobId,
            String username,
            byte[] voiceBytes,
            String voiceFilename,
            byte[] faceBytes,
            String faceFilename
    ) throws IOException;
}