package com.bioaccess.service;

import com.bioaccess.entity.EnrollmentJob;

/**
 * Enrollment service interface defining enrollment job management operations.
 */
public interface IEnrollmentService {

    /**
     * Mark an enrollment job as failed.
     *
     * @param jobId   job ID
     * @param message error message
     */
    void markFailed(Long jobId, String message);
}