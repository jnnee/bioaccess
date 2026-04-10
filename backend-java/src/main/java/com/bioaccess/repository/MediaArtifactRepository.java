package com.bioaccess.repository;

import com.bioaccess.entity.MediaArtifact;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface MediaArtifactRepository extends JpaRepository<MediaArtifact, Long> {

    List<MediaArtifact> findByUserId(Long userId);
}