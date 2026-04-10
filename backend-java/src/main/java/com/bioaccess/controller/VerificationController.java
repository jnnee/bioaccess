package com.bioaccess.controller;

import com.bioaccess.entity.VerificationSession;
import com.bioaccess.service.IVerificationService;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@RestController
@RequestMapping("/api/verify")
public class VerificationController {

    private final IVerificationService verificationService;

    public VerificationController(IVerificationService verificationService) {
        this.verificationService = verificationService;
    }

    @PostMapping(value = "/biometric", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public VerificationSession verifyBiometric(
            @RequestPart("voice") MultipartFile voice,
            @RequestPart("face") MultipartFile face
    ) throws IOException {
        return verificationService.verifyBiometric(
                voice.getBytes(),
                voice.getOriginalFilename(),
                face.getBytes(),
                face.getOriginalFilename()
        );
    }

    @PostMapping(value = "/video", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public VerificationSession verifyVideo(@RequestPart("video") MultipartFile video) throws IOException {
        return verificationService.verifyFromVideo(video.getBytes(), video.getOriginalFilename());
    }
}