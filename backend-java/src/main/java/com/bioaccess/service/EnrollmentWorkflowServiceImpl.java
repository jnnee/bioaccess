package com.bioaccess.service;

import com.bioaccess.entity.EnrollmentJob;
import com.bioaccess.entity.EnrollmentJobStatus;
import com.bioaccess.entity.MediaArtifact;
import com.bioaccess.entity.MediaKind;
import com.bioaccess.entity.User;
import com.bioaccess.inference.InferenceClient;
import com.bioaccess.repository.EnrollmentJobRepository;
import com.bioaccess.repository.MediaArtifactRepository;
import com.bioaccess.repository.UserRepository;
import com.bioaccess.storage.StorageService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.IOException;
import java.time.Instant;

/**
 * Orchestrates: inference (voice then face) → DB + file storage. Rolls back on failure.
 */
@Service
public class EnrollmentWorkflowServiceImpl implements IEnrollmentWorkflowService {

    private static final Logger log = LoggerFactory.getLogger(EnrollmentWorkflowServiceImpl.class);

    private final EnrollmentJobRepository jobRepository;
    private final IEnrollmentService enrollmentService;
    private final UserRepository userRepository;
    private final MediaArtifactRepository mediaArtifactRepository;
    private final InferenceClient inferenceClient;
    private final StorageService storageService;

    public EnrollmentWorkflowServiceImpl(
            EnrollmentJobRepository jobRepository,
            IEnrollmentService enrollmentService,
            UserRepository userRepository,
            MediaArtifactRepository mediaArtifactRepository,
            InferenceClient inferenceClient,
            StorageService storageService
    ) {
        this.jobRepository = jobRepository;
        this.enrollmentService = enrollmentService;
        this.userRepository = userRepository;
        this.mediaArtifactRepository = mediaArtifactRepository;
        this.inferenceClient = inferenceClient;
        this.storageService = storageService;
    }

    @Transactional
    public User enroll(
            Long jobId,
            String username,
            byte[] voiceBytes,
            String voiceFilename,
            byte[] faceBytes,
            String faceFilename
    ) throws IOException {
        log.info("Enrollment started: jobId={}, username={}", jobId, username);
        EnrollmentJob job = jobRepository.findById(jobId)
                .orElseThrow(() -> {
                    log.warn("Enrollment rejected: job not found, jobId={}", jobId);
                    return new IllegalArgumentException("job not found");
                });
        if (!job.getUsername().equals(username)) {
            log.warn("Enrollment rejected: username mismatch, jobId={}, expectedUsername={}, actualUsername={}", jobId, job.getUsername(), username);
            throw new IllegalArgumentException("username mismatch");
        }

        if (userRepository.findByUsername(username).isPresent()) {
            log.warn("Enrollment rejected: user already exists, jobId={}, username={}", jobId, username);
            enrollmentService.markFailed(job.getId(), "User already exists: " + username);
            throw new IllegalStateException("User already exists: " + username);
        }

        job.setStatus(EnrollmentJobStatus.IN_PROGRESS);
        job.setUpdatedAt(Instant.now());
        jobRepository.save(job);

        try {
            log.info("Enrollment inference started: jobId={}, username={}, step=voice-embedding", jobId, username);
            var voiceEmb = inferenceClient.voiceEmbedding(voiceBytes, voiceFilename != null ? voiceFilename : "voice.wav", 16_000);
            log.info("Enrollment inference completed: jobId={}, username={}, step=voice-embedding, embeddingSize={}", jobId, username, voiceEmb.size());

            log.info("Enrollment inference started: jobId={}, username={}, step=face-embedding", jobId, username);
            var faceEmb = inferenceClient.faceEmbedding(faceBytes, faceFilename != null ? faceFilename : "face.jpg");
            log.info("Enrollment inference completed: jobId={}, username={}, step=face-embedding, embeddingSize={}", jobId, username, faceEmb.size());

            User u = new User();
            u.setUsername(username);
            u.setVoiceEmbedding(voiceEmb);
            u.setFaceEmbedding(faceEmb);
            u = userRepository.save(u);
            log.info("Enrollment user persisted: jobId={}, userId={}, username={}", jobId, u.getId(), username);

            StorageService.StoredBlob vBlob = storageService.saveUserBlob(username, safeName(voiceFilename, "voice.wav"), voiceBytes);
            StorageService.StoredBlob fBlob = storageService.saveUserBlob(username, safeName(faceFilename, "face.jpg"), faceBytes);
            log.info("Enrollment media persisted: jobId={}, username={}, voicePath={}, facePath={}", jobId, username, vBlob.relativePath(), fBlob.relativePath());

            MediaArtifact maV = new MediaArtifact();
            maV.setKind(MediaKind.VOICE_SAMPLE);
            maV.setRelativePath(vBlob.relativePath());
            maV.setSha256Hex(vBlob.sha256Hex());
            maV.setUserId(u.getId());
            maV.setEnrollmentJobId(jobId);
            mediaArtifactRepository.save(maV);

            MediaArtifact maF = new MediaArtifact();
            maF.setKind(MediaKind.FACE_SAMPLE);
            maF.setRelativePath(fBlob.relativePath());
            maF.setSha256Hex(fBlob.sha256Hex());
            maF.setUserId(u.getId());
            maF.setEnrollmentJobId(jobId);
            mediaArtifactRepository.save(maF);

            job.setStatus(EnrollmentJobStatus.COMPLETED);
            job.setUserId(u.getId());
            job.setUpdatedAt(Instant.now());
            jobRepository.save(job);
            log.info("Enrollment completed successfully: jobId={}, userId={}, username={}", jobId, u.getId(), username);
            return u;
        } catch (Exception e) {
            log.error("Enrollment failed: jobId={}, username={}", jobId, username, e);
            enrollmentService.markFailed(
                    job.getId(),
                    e.getMessage() != null ? e.getMessage() : e.toString()
            );
            throw e;
        }
    }

    private static String safeName(String original, String fallback) {
        if (original == null || original.isBlank()) {
            return fallback;
        }
        String base = original.replace("\\", "/");
        int slash = base.lastIndexOf('/');
        String name = slash >= 0 ? base.substring(slash + 1) : base;
        if (name.isBlank()) {
            return fallback;
        }
        return name.replaceAll("[^a-zA-Z0-9._-]", "_");
    }
}