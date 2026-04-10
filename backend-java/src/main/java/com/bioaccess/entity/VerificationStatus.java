package com.bioaccess.entity;

public enum VerificationStatus {
    OPEN,
    MATCHED,
    NO_MATCH,
    MISMATCH,       // voice vs face point to different users
    TIMEOUT,
    ERROR
}