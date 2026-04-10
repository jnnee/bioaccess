package com.bioaccess.inference;

import com.bioaccess.inference.dto.BatchScoreRequest;
import com.bioaccess.inference.dto.BatchScoreResponse;
import com.bioaccess.inference.dto.EmbeddingResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientResponseException;
import reactor.core.publisher.Mono;

import java.util.List;

/**
 * Calls the Python inference service (algorithms only). No business rules here.
 */
@Service
public class InferenceClient {

    private static final Logger log = LoggerFactory.getLogger(InferenceClient.class);
    private final WebClient inferenceWebClient;

    public InferenceClient(WebClient inferenceWebClient) {
        this.inferenceWebClient = inferenceWebClient;
    }

    public BatchScoreResponse voiceBatchScore(List<Double> probe, List<List<Double>> gallery) {
        return postBatchScore("/v1/voice/batch_score", probe, gallery);
    }

    public BatchScoreResponse faceBatchScore(List<Double> probe, List<List<Double>> gallery) {
        return postBatchScore("/v1/face/batch_score", probe, gallery);
    }

    /**
     * Multipart upload to Python /v1/voice/embedding (.wav / raw PCM per service rules).
     */
    public List<Double> voiceEmbedding(byte[] audioBytes, String filename, int sampleRate) {
        log.info(
                "Inference request started: voice embedding, filename={}, bytes={}, sampleRate={}",
                filename,
                audioBytes != null ? audioBytes.length : 0,
                sampleRate
        );
        MultiValueMap<String, Object> parts = new LinkedMultiValueMap<>();
        parts.add("file", new ByteArrayResource(audioBytes) {
            @Override
            public String getFilename() {
                return filename;
            }
        });
        try {
            EmbeddingResponse r = inferenceWebClient.post()
                    .uri(uriBuilder -> uriBuilder.path("/v1/voice/embedding")
                            .queryParam("sample_rate", sampleRate)
                            .build())
                    .body(BodyInserters.fromMultipartData(parts))
                    .retrieve()
                    .bodyToMono(EmbeddingResponse.class)
                    .block();
            List<Double> embedding = r != null ? r.embedding() : List.of();
            log.info("Inference request completed: voice embedding, filename={}, embeddingSize={}", filename, embedding.size());
            return embedding;
        } catch (Exception e) {
            log.error("Inference request failed: voice embedding, filename={}", filename, e);
            throw new IllegalStateException("Inference voice embedding failed: " + e.getMessage(), e);
        }
    }

    /** Extract 16 kHz mono WAV bytes from a video file via Python /v1/video/extract_wav. */
    public byte[] videoExtractWav(byte[] videoBytes, String filename) {
        String resolvedFilename = filename != null ? filename : "upload.mp4";
        log.info(
                "Inference request started: video extract wav, filename={}, bytes={}",
                resolvedFilename,
                videoBytes != null ? videoBytes.length : 0
        );
        MultiValueMap<String, Object> parts = new LinkedMultiValueMap<>();
        parts.add("file", new ByteArrayResource(videoBytes) {
            @Override
            public String getFilename() {
                return resolvedFilename;
            }
        });
        try {
            byte[] wav = inferenceWebClient.post()
                    .uri(uriBuilder -> uriBuilder.path("/v1/video/extract_wav")
                            .queryParam("sample_rate", 16_000)
                            .build())
                    .body(BodyInserters.fromMultipartData(parts))
                    .retrieve()
                    .bodyToMono(byte[].class)
                    .block();
            byte[] result = wav != null ? wav : new byte[0];
            log.info("Inference request completed: video extract wav, filename={}, wavBytes={}", resolvedFilename, result.length);
            return result;
        } catch (Exception e) {
            log.error("Inference request failed: video extract wav, filename={}", resolvedFilename, e);
            throw new IllegalStateException("Inference video extract failed: " + e.getMessage(), e);
        }
    }

    public List<Double> faceEmbedding(byte[] imageBytes, String filename) {
        log.info(
                "Inference request started: face embedding, filename={}, bytes={}",
                filename,
                imageBytes != null ? imageBytes.length : 0
        );
        MultiValueMap<String, Object> parts = new LinkedMultiValueMap<>();
        parts.add("file", new ByteArrayResource(imageBytes) {
            @Override
            public String getFilename() {
                return filename;
            }
        });
        try {
            EmbeddingResponse r = inferenceWebClient.post()
                    .uri("/v1/face/embedding")
                    .body(BodyInserters.fromMultipartData(parts))
                    .retrieve()
                    .bodyToMono(EmbeddingResponse.class)
                    .block();
            List<Double> embedding = r != null ? r.embedding() : List.of();
            log.info("Inference request completed: face embedding, filename={}, embeddingSize={}", filename, embedding.size());
            return embedding;
        } catch (Exception e) {
            log.error("Inference request failed: face embedding, filename={}", filename, e);
            throw new IllegalStateException("Inference face embedding failed: " + e.getMessage(), e);
        }
    }

    private BatchScoreResponse postBatchScore(String path, List<Double> probe, List<List<Double>> gallery) {
        log.info(
                "Inference request started: batch score, path={}, probeSize={}, gallerySize={}",
                path,
                probe != null ? probe.size() : 0,
                gallery != null ? gallery.size() : 0
        );
        try {
            BatchScoreResponse response = inferenceWebClient.post()
                    .uri(path)
                    .bodyValue(new BatchScoreRequest(probe, gallery))
                    .retrieve()
                    .bodyToMono(BatchScoreResponse.class)
                    .onErrorMap(WebClientResponseException.class, ex -> {
                        log.warn("Inference HTTP error: path={}, status={}, body={}", path, ex.getStatusCode(), ex.getResponseBodyAsString());
                        return ex;
                    })
                    .block();
            log.info("Inference request completed: batch score, path={}, responsePresent={}", path, response != null);
            return response;
        } catch (Exception e) {
            log.error("Inference request failed: batch score, path={}", path, e);
            throw new IllegalStateException("Inference service unavailable: " + e.getMessage(), e);
        }
    }

    /** Non-blocking variant for reactive stacks */
    public Mono<BatchScoreResponse> voiceBatchScoreAsync(List<Double> probe, List<List<Double>> gallery) {
        log.info(
                "Inference async request started: voice batch score, probeSize={}, gallerySize={}",
                probe != null ? probe.size() : 0,
                gallery != null ? gallery.size() : 0
        );
        return inferenceWebClient.post()
                .uri("/v1/voice/batch_score")
                .bodyValue(new BatchScoreRequest(probe, gallery))
                .retrieve()
                .bodyToMono(BatchScoreResponse.class);
    }
}
