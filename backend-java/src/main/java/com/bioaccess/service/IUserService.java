package com.bioaccess.service;

import com.bioaccess.entity.User;

import java.util.List;

/**
 * User service interface defining user management operations.
 */
public interface IUserService {

    /**
     * Retrieve all users.
     *
     * @return list of all users
     */
    List<User> findAll();

    /**
     * Retrieve a user by ID.
     *
     * @param id user ID
     * @return the user
     * @throws IllegalArgumentException if user not found
     */
    User getById(Long id);

    /**
     * Create a new user.
     *
     * @param username        username
     * @param faceEmbedding   face embedding vector (can be null)
     * @param voiceEmbedding  voice embedding vector (can be null)
     * @return created user
     * @throws IllegalArgumentException if username is blank or already exists
     */
    User create(String username, List<Double> faceEmbedding, List<Double> voiceEmbedding);

    /**
     * Delete a user by ID.
     *
     * @param id user ID to delete
     */
    void deleteById(Long id);
}