package com.bioaccess.repository;

import com.bioaccess.entity.VerificationSession;
import org.springframework.data.jpa.repository.JpaRepository;

public interface VerificationSessionRepository extends JpaRepository<VerificationSession, Long> {
}