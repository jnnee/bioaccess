package com.bioaccess;

import com.bioaccess.config.BioaccessProperties;
import com.bioaccess.config.InferenceProperties;
import com.bioaccess.config.StorageProperties;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

@SpringBootApplication
@EnableConfigurationProperties({InferenceProperties.class, BioaccessProperties.class, StorageProperties.class})
public class BioAccessApplication {

    public static void main(String[] args) {
        SpringApplication.run(BioAccessApplication.class, args);
    }
}
