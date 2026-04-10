package com.bioaccess.repository;

import com.bioaccess.entity.User;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface UserRepository extends JpaRepository<User, Long> {

    Optional<User> findByUsername(String username);

    Page<User> findByVoiceEmbeddingIsNotNull(Pageable pageable);

    Page<User> findByFaceEmbeddingIsNotNull(Pageable pageable);
}