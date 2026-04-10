package com.bioaccess.common.exception;

/**
 * Error code enumeration for business exceptions.
 */
public enum ErrorCode {

    // Common errors
    INVALID_REQUEST("INVALID_REQUEST", "Invalid request"),
    NOT_FOUND("NOT_FOUND", "Resource not found"),
    CONFLICT("CONFLICT", "Resource conflict"),

    // User errors
    USER_NOT_FOUND("USER_NOT_FOUND", "User not found"),
    USER_ALREADY_EXISTS("USER_ALREADY_EXISTS", "User already exists"),
    USERNAME_REQUIRED("USERNAME_REQUIRED", "Username is required"),

    // Enrollment errors
    ENROLLMENT_JOB_NOT_FOUND("ENROLLMENT_JOB_NOT_FOUND", "Enrollment job not found"),
    ENROLLMENT_FAILED("ENROLLMENT_FAILED", "Enrollment failed"),

    // Verification errors
    VERIFICATION_SESSION_NOT_FOUND("VERIFICATION_SESSION_NOT_FOUND", "Verification session not found"),
    VERIFICATION_FAILED("VERIFICATION_FAILED", "Verification failed"),
    VERIFICATION_TIMEOUT("VERIFICATION_TIMEOUT", "Verification timeout"),

    // Storage errors
    STORAGE_ERROR("STORAGE_ERROR", "Storage operation failed"),

    // Inference errors
    INFERENCE_ERROR("INFERENCE_ERROR", "Inference service error");

    private final String code;
    private final String message;

    ErrorCode(String code, String message) {
        this.code = code;
        this.message = message;
    }

    public String getCode() {
        return code;
    }

    public String getMessage() {
        return message;
    }
}