package com.bioaccess.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "storage")
public class StorageProperties {

    /** Root directory for persisted media (voice/face files per user). */
    private String root = System.getProperty("user.home") + "/bioaccess-storage";

    public String getRoot() {
        return root;
    }

    public void setRoot(String root) {
        this.root = root;
    }
}
