package com.hbut.hospital.common;

import io.jsonwebtoken.Claims;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class JwtUtilTest {

    @Test
    void createAndParseToken() {
        JwtUtil jwt = new JwtUtil("unit-test-secret-key-which-is-long-enough-2026", 120);
        String token = jwt.create(1001L, "patient", 1);
        Claims claims = jwt.parse(token);
        assertEquals("1001", claims.getSubject());
        assertEquals("patient", claims.get("username"));
        assertEquals(1, ((Number) claims.get("role")).intValue());
        assertNotNull(claims.getId());
    }
}
