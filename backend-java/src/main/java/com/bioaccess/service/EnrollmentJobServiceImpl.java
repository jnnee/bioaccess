package com.bioaccess.service;

import com.bioaccess.entity.EnrollmentJob;
import com.bioaccess.entity.EnrollmentJobStatus;
import com.bioaccess.repository.EnrollmentJobRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;

/**
 * Enrollment job service implementation.
 */
@Service
public class EnrollmentJobServiceImpl implements IEnrollmentService {

    private final EnrollmentJobRepository jobRepository;

    public EnrollmentJobServiceImpl(EnrollmentJobRepository jobRepository) {
        this.jobRepository = jobRepository;
    }

    @Override
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void markFailed(Long jobId, String message) {
        jobRepository.findById(jobId).ifPresent(job -> {
            job.setStatus(EnrollmentJobStatus.FAILED);
            String msg = message == null ? "" : message;
            if (msg.length() > 1900) {
                msg = msg.substring(0, 1900);
            }
            job.setErrorMessage(msg);
            job.setUpdatedAt(Instant.now());
            jobRepository.save(job);
        });
    }
}