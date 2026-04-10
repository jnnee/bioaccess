package com.bioaccess.storage;

import com.bioaccess.config.StorageProperties;
import org.apache.commons.codec.digest.DigestUtils;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

@Service
public class StorageService {

    private final StorageProperties storageProperties;

    public StorageService(StorageProperties storageProperties) {
        this.storageProperties = storageProperties;
    }

    public Path root() {
        return Paths.get(storageProperties.getRoot()).toAbsolutePath().normalize();
    }

    /**
     * Write bytes under {@code <root>/<safeUsername>/<fileName>} and return path relative to root.
     */
    public StoredBlob saveUserBlob(String username, String fileName, byte[] data) throws IOException {
        String safe = username.replaceAll("[^a-zA-Z0-9._-]", "_");
        Path dir = root().resolve(safe);
        Files.createDirectories(dir);
        Path target = dir.resolve(fileName);
        Files.write(target, data);
        String relative = safe + "/" + fileName;
        String sha = DigestUtils.sha256Hex(data);
        return new StoredBlob(relative, sha);
    }

    public record StoredBlob(String relativePath, String sha256Hex) {
    }
}
