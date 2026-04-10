package com.bioaccess.controller;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class PageController {

    private static final Logger log = LoggerFactory.getLogger(PageController.class);

    @GetMapping("/")
    public String index() {
        log.info("Page request received: GET /");
        return "index";
    }

    @GetMapping("/ui/register")
    public String register() {
        log.info("Page request received: GET /ui/register");
        return "register";
    }

    @GetMapping("/ui/verify")
    public String verify() {
        log.info("Page request received: GET /ui/verify");
        return "verify";
    }

    @GetMapping("/ui/users")
    public String users() {
        log.info("Page request received: GET /ui/users");
        return "users";
    }
}