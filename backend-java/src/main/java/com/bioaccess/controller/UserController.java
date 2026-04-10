package com.bioaccess.controller;

import com.bioaccess.dto.user.UserRequest;
import com.bioaccess.entity.User;
import com.bioaccess.service.IUserService;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/users")
public class UserController {

    private static final Logger log = LoggerFactory.getLogger(UserController.class);

    private final IUserService userService;

    public UserController(IUserService userService) {
        this.userService = userService;
    }

    @GetMapping
    public List<User> list() {
        log.info("User API request received: GET /api/users");
        List<User> users = userService.findAll();
        log.info("User API request completed: GET /api/users, returned {} users", users.size());
        return users;
    }

    @GetMapping("/{id}")
    public User get(@PathVariable Long id) {
        log.info("User API request received: GET /api/users/{}", id);
        User user = userService.getById(id);
        log.info("User API request completed: GET /api/users/{}, username={}", id, user.getUsername());
        return user;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public User create(@Valid @RequestBody UserRequest req) {
        log.info("User API request received: POST /api/users, username={}", req.getUsername());
        User user = userService.create(req.getUsername(), req.getFaceEmbedding(), req.getVoiceEmbedding());
        log.info("User API request completed: POST /api/users, userId={}, username={}", user.getId(), user.getUsername());
        return user;
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        log.info("User API request received: DELETE /api/users/{}", id);
        userService.deleteById(id);
        log.info("User API request completed: DELETE /api/users/{}", id);
    }
}