package com.hbut.hospital.common;

public record CurrentUser(Long userId, String username, Integer role) {
    public static final String ATTR = "CURRENT_USER";

    public boolean isAdmin() { return role != null && role == 3; }
    public boolean isDoctor() { return role != null && role == 2; }
    public boolean isPatient() { return role != null && role == 1; }
}
