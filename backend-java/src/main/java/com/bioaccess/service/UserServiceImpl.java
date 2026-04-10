package com.bioaccess.service;

import com.bioaccess.entity.User;
import com.bioaccess.repository.MediaArtifactRepository;
import com.bioaccess.repository.UserRepository;
import com.bioaccess.storage.StorageService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.file.Files;
import java.util.List;

/**
 * User service implementation.
 */
@Service
public class UserServiceImpl implements IUserService {

    private static final Logger log = LoggerFactory.getLogger(UserServiceImpl.class);

    private final UserRepository userRepository;
    private final MediaArtifactRepository mediaArtifactRepository;
    private final StorageService storageService;

    public UserServiceImpl(
            UserRepository userRepository,
            MediaArtifactRepository mediaArtifactRepository,
            StorageService storageService
    ) {
        this.userRepository = userRepository;
        this.mediaArtifactRepository = mediaArtifactRepository;
        this.storageService = storageService;
    }

    @Override
    public List<User> findAll() {
        List<User> users = userRepository.findAll();
        log.info("User query completed: returned {} users", users.size());
        return users;
    }

    @Override
    public User getById(Long id) {
        log.info("Looking up user by id={}", id);
        return userRepository.findById(id)
                .orElseThrow(() -> {
                    log.warn("User lookup failed: user not found, id={}", id);
                    return new IllegalArgumentException("User not found: " + id);
                });
    }

    @Override
    public User create(String username, List<Double> faceEmbedding, List<Double> voiceEmbedding) {
        log.info(
                "Creating user request received: username={}, faceEmbeddingPresent={}, voiceEmbeddingPresent={}",
                username,
                faceEmbedding != null && !faceEmbedding.isEmpty(),
                voiceEmbedding != null && !voiceEmbedding.isEmpty()
        );
        if (username == null || username.isBlank()) {
            log.warn("User creation rejected: username required");
            throw new IllegalArgumentException("username required");
        }
        String normalizedUsername = username.strip();
        userRepository.findByUsername(normalizedUsername).ifPresent(u -> {
            log.warn("User creation rejected: username already exists, username={}", normalizedUsername);
            throw new IllegalArgumentException("User already exists: " + normalizedUsername);
        });
        User u = new User();
        u.setUsername(normalizedUsername);
        u.setFaceEmbedding(faceEmbedding);
        u.setVoiceEmbedding(voiceEmbedding);
        User savedUser = userRepository.save(u);
        log.info("User created successfully: userId={}, username={}", savedUser.getId(), savedUser.getUsername());
        return savedUser;
    }

    @Override
    @Transactional
    public void deleteById(Long id) {
        log.info("Deleting user by id={}", id);
        int artifactCount = mediaArtifactRepository.findByUserId(id).size();
        mediaArtifactRepository.findByUserId(id).forEach(ma -> {
            try {
                Files.deleteIfExists(storageService.root().resolve(ma.getRelativePath()));
            } catch (Exception ignored) {
                log.warn("Failed to delete stored artifact for userId={}, path={}", id, ma.getRelativePath());
            }
            mediaArtifactRepository.delete(ma);
        });
        userRepository.deleteById(id);
        log.info("User deleted: userId={}, deletedArtifacts={}", id, artifactCount);
    }
}