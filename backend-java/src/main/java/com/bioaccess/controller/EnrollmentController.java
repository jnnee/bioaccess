package com.bioaccess.controller;

import com.bioaccess.entity.EnrollmentJob;
import com.bioaccess.entity.EnrollmentJobStatus;
import com.bioaccess.entity.User;
import com.bioaccess.repository.EnrollmentJobRepository;
import com.bioaccess.service.IEnrollmentWorkflowService;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/enrollment")
public class EnrollmentController {

    private final EnrollmentJobRepository enrollmentJobRepository;
    private final IEnrollmentWorkflowService enrollmentWorkflowService;

    public EnrollmentController(
            EnrollmentJobRepository enrollmentJobRepository,
            IEnrollmentWorkflowService enrollmentWorkflowService
    ) {
        this.enrollmentJobRepository = enrollmentJobRepository;
        this.enrollmentWorkflowService = enrollmentWorkflowService;
    }

    /**
     * Register user: voice file first, then face image (orchestrated in service).
     */
    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<Map<String, Object>> enroll(
            @RequestParam String username,
            @RequestPart("voice") MultipartFile voice,
            @RequestPart("face") MultipartFile face
    ) throws IOException {
        if (username == null || username.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "username required"));
        }
        EnrollmentJob job = new EnrollmentJob();
        job.setUsername(username.strip());
        job.setStatus(EnrollmentJobStatus.PENDING);
        job = enrollmentJobRepository.save(job);

        try {
            User u = enrollmentWorkflowService.enroll(
                    job.getId(),
                    username.strip(),
                    voice.getBytes(),
                    voice.getOriginalFilename(),
                    face.getBytes(),
                    face.getOriginalFilename()
            );
            Map<String, Object> body = new LinkedHashMap<>();
            body.put("jobId", job.getId());
            body.put("userId", u.getId());
            body.put("username", u.getUsername());
            return ResponseEntity.status(HttpStatus.CREATED).body(body);
        } catch (IllegalStateException e) {
            Map<String, Object> body = new LinkedHashMap<>();
            body.put("jobId", job.getId());
            body.put("error", e.getMessage());
            return ResponseEntity.status(HttpStatus.CONFLICT).body(body);
        }
    }
}