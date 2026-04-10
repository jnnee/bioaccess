package com.bioaccess.service;

import com.bioaccess.config.BioaccessProperties;
import com.bioaccess.entity.VerificationSession;
import com.bioaccess.entity.VerificationStatus;
import com.bioaccess.inference.InferenceClient;
import com.bioaccess.matching.GalleryMatchingService;
import com.bioaccess.matching.MatchCandidate;
import com.bioaccess.repository.VerificationSessionRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.IOException;
import java.time.Instant;
import java.util.Optional;

/**
 * Biometric verification workflow implementation.
 */
@Service
public class VerificationWorkflowServiceImpl implements IVerificationService {

    private static final Logger log = LoggerFactory.getLogger(VerificationWorkflowServiceImpl.class);

    private final VerificationSessionRepository sessionRepository;
    private final InferenceClient inferenceClient;
    private final GalleryMatchingService galleryMatchingService;
    private final BioaccessProperties bioaccessProperties;

    public VerificationWorkflowServiceImpl(
            VerificationSessionRepository sessionRepository,
            InferenceClient inferenceClient,
            GalleryMatchingService galleryMatchingService,
            BioaccessProperties bioaccessProperties
    ) {
        this.sessionRepository = sessionRepository;
        this.inferenceClient = inferenceClient;
        this.galleryMatchingService = galleryMatchingService;
        this.bioaccessProperties = bioaccessProperties;
    }

    @Override
    @Transactional
    public VerificationSession verifyBiometric(
            byte[] voiceBytes,
            String voiceFilename,
            byte[] faceBytes,
            String faceFilename
    ) {
        int sec = bioaccessProperties.getVerification().getTimeoutSeconds();
        Instant deadline = Instant.now().plusSeconds(sec);

        VerificationSession session = new VerificationSession();
        session.setExpiresAt(deadline);
        session.setStatus(VerificationStatus.OPEN);
        session = sessionRepository.save(session);
        log.info("Biometric verification started: sessionId={}, timeoutSeconds={}", session.getId(), sec);

        try {
            if (Instant.now().isAfter(deadline)) {
                session.setStatus(VerificationStatus.TIMEOUT);
                session.setDetailMessage("timeout before embedding");
                log.warn("Biometric verification timed out before embedding: sessionId={}", session.getId());
                return sessionRepository.save(session);
            }

            var voiceProbe = inferenceClient.voiceEmbedding(voiceBytes, voiceFilename != null ? voiceFilename : "probe.wav", 16_000);
            Optional<MatchCandidate> vMatch = galleryMatchingService.bestVoiceMatch(voiceProbe, deadline);
            log.info("Biometric verification voice stage completed: sessionId={}, matched={}", session.getId(), vMatch.isPresent());

            if (Instant.now().isAfter(deadline)) {
                session.setStatus(VerificationStatus.TIMEOUT);
                session.setDetailMessage("timeout after voice scan");
                log.warn("Biometric verification timed out after voice scan: sessionId={}", session.getId());
                return sessionRepository.save(session);
            }

            var faceProbe = inferenceClient.faceEmbedding(faceBytes, faceFilename != null ? faceFilename : "probe.jpg");
            Optional<MatchCandidate> fMatch = galleryMatchingService.bestFaceMatch(faceProbe, deadline);
            log.info("Biometric verification face stage completed: sessionId={}, matched={}", session.getId(), fMatch.isPresent());

            if (vMatch.isPresent()) {
                MatchCandidate match = vMatch.get();
                session.setVoiceMatchedUsername(match.username());
                session.setVoiceScore(match.score());
            }
            if (fMatch.isPresent()) {
                MatchCandidate match = fMatch.get();
                session.setFaceMatchedUsername(match.username());
                session.setFaceScore(match.score());
            }

            if (vMatch.isEmpty() || fMatch.isEmpty()) {
                session.setStatus(VerificationStatus.NO_MATCH);
                session.setDetailMessage("voice or face below threshold or gallery empty");
                log.info("Biometric verification completed with no match: sessionId={}, voiceMatched={}, faceMatched={}", session.getId(), vMatch.isPresent(), fMatch.isPresent());
                return sessionRepository.save(session);
            }

            if (vMatch.get().username().equals(fMatch.get().username())) {
                session.setStatus(VerificationStatus.MATCHED);
                session.setDetailMessage("voice and face agree");
                log.info("Biometric verification matched: sessionId={}, username={}", session.getId(), vMatch.get().username());
            } else {
                session.setStatus(VerificationStatus.MISMATCH);
                session.setDetailMessage(
                        "voice=" + vMatch.get().username() + " face=" + fMatch.get().username()
                );
                log.warn("Biometric verification mismatch: sessionId={}, voiceUsername={}, faceUsername={}", session.getId(), vMatch.get().username(), fMatch.get().username());
            }
            return sessionRepository.save(session);
        } catch (Exception e) {
            session.setStatus(VerificationStatus.ERROR);
            session.setDetailMessage(e.getMessage());
            log.error("Biometric verification failed: sessionId={}", session.getId(), e);
            return sessionRepository.save(session);
        }
    }

    @Override
    @Transactional
    public VerificationSession verifyFromVideo(byte[] videoBytes, String videoFilename) {
        int sec = bioaccessProperties.getVerification().getTimeoutSeconds();
        Instant deadline = Instant.now().plusSeconds(sec);

        VerificationSession session = new VerificationSession();
        session.setExpiresAt(deadline);
        session.setStatus(VerificationStatus.OPEN);
        session = sessionRepository.save(session);
        log.info("Video verification started: sessionId={}, filename={}, timeoutSeconds={}", session.getId(), videoFilename, sec);

        try {
            byte[] wav = inferenceClient.videoExtractWav(videoBytes, videoFilename != null ? videoFilename : "probe.mp4");
            log.info("Video verification extract completed: sessionId={}, wavBytes={}", session.getId(), wav.length);
            var probe = inferenceClient.voiceEmbedding(wav, "extracted.wav", 16_000);
            Optional<MatchCandidate> v = galleryMatchingService.bestVoiceMatch(probe, deadline);
            if (v.isEmpty()) {
                session.setStatus(VerificationStatus.NO_MATCH);
                session.setDetailMessage("no voice match from video audio");
                log.info("Video verification completed with no match: sessionId={}", session.getId());
            } else {
                session.setVoiceMatchedUsername(v.get().username());
                session.setVoiceScore(v.get().score());
                session.setStatus(VerificationStatus.MATCHED);
                session.setDetailMessage("voice-only match from video");
                log.info("Video verification matched: sessionId={}, username={}, score={}", session.getId(), v.get().username(), v.get().score());
            }
            return sessionRepository.save(session);
        } catch (Exception e) {
            session.setStatus(VerificationStatus.ERROR);
            session.setDetailMessage(e.getMessage());
            log.error("Video verification failed: sessionId={}, filename={}", session.getId(), videoFilename, e);
            return sessionRepository.save(session);
        }
    }
}