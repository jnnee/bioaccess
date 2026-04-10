package com.bioaccess.matching;

import com.bioaccess.config.BioaccessProperties;
import com.bioaccess.inference.InferenceClient;
import com.bioaccess.entity.User;
import com.bioaccess.repository.UserRepository;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * MySQL gallery scan + Python batch_score (voice / face modalities).
 */
@Service
public class GalleryMatchingService {

    private final UserRepository userRepository;
    private final InferenceClient inferenceClient;
    private final BioaccessProperties bioaccessProperties;

    public GalleryMatchingService(
            UserRepository userRepository,
            InferenceClient inferenceClient,
            BioaccessProperties bioaccessProperties
    ) {
        this.userRepository = userRepository;
        this.inferenceClient = inferenceClient;
        this.bioaccessProperties = bioaccessProperties;
    }

    public Optional<MatchCandidate> bestVoiceMatch(List<Double> probe, Instant deadline) {
        return bestMatch(probe, deadline, true);
    }

    public Optional<MatchCandidate> bestFaceMatch(List<Double> probe, Instant deadline) {
        return bestMatch(probe, deadline, false);
    }

    private Optional<MatchCandidate> bestMatch(List<Double> probe, Instant deadline, boolean voice) {
        if (probe == null || probe.isEmpty()) {
            return Optional.empty();
        }
        int batch = bioaccessProperties.getMatch().getGalleryBatchSize();
        double minCos = voice
                ? bioaccessProperties.getThreshold().getVoiceMinCosine()
                : bioaccessProperties.getThreshold().getFaceMinCosine();

        String bestUser = null;
        double bestScore = Double.NEGATIVE_INFINITY;
        int pageIdx = 0;

        while (true) {
            if (Instant.now().isAfter(deadline)) {
                return Optional.empty();
            }
            Page<User> page = voice
                    ? userRepository.findByVoiceEmbeddingIsNotNull(PageRequest.of(pageIdx, batch))
                    : userRepository.findByFaceEmbeddingIsNotNull(PageRequest.of(pageIdx, batch));

            List<User> chunk = page.getContent();
            if (chunk.isEmpty()) {
                break;
            }

            List<List<Double>> gallery = new ArrayList<>(chunk.size());
            for (User u : chunk) {
                List<Double> emb = voice ? u.getVoiceEmbedding() : u.getFaceEmbedding();
                gallery.add(emb != null ? emb : List.of());
            }

            List<Double> scores = voice
                    ? inferenceClient.voiceBatchScore(probe, gallery).scores()
                    : inferenceClient.faceBatchScore(probe, gallery).scores();

            for (int i = 0; i < scores.size() && i < chunk.size(); i++) {
                double s = scores.get(i);
                if (s > bestScore) {
                    bestScore = s;
                    bestUser = chunk.get(i).getUsername();
                }
            }

            if (!page.hasNext()) {
                break;
            }
            pageIdx++;
        }

        if (bestUser == null || bestScore < minCos) {
            return Optional.empty();
        }
        return Optional.of(new MatchCandidate(bestUser, bestScore));
    }
}
