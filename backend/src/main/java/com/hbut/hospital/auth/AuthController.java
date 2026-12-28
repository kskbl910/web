package com.hbut.hospital.auth;

import com.hbut.hospital.common.*;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.concurrent.TimeUnit;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final JdbcTemplate jdbc;
    private final JwtUtil jwt;
    private final IdWorker ids;
    private final StringRedisTemplate redis;
    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();

    public AuthController(JdbcTemplate jdbc, JwtUtil jwt, IdWorker ids, StringRedisTemplate redis) {
        this.jdbc = jdbc;
        this.jwt = jwt;
        this.ids = ids;
        this.redis = redis;
    }

    @PostMapping("/register")
    public R register(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String password = body.get("password");
        String realName = body.getOrDefault("realName", username);
        String phone = body.get("phone");
        if (phone != null && phone.isBlank()) phone = null;
        if (username == null || username.length() < 3 || password == null || password.length() < 6) {
            throw new BizException("用户名至少3位，密码至少6位");
        }
        Long count = jdbc.queryForObject(
                "SELECT COUNT(*) FROM sys_user WHERE username=? OR (? IS NOT NULL AND phone=?)",
                Long.class, username, phone, phone);
        if (count != null && count > 0) throw new BizException(40902, "用户名或手机号已存在");

        long userId = ids.nextId();
        jdbc.update("INSERT INTO sys_user(id,username,password,real_name,phone,role,status) VALUES(?,?,?,?,?,1,1)",
                userId, username, encoder.encode(password), realName, phone);
        long patientId = ids.nextId();
        jdbc.update("""
                INSERT INTO patient(id,account_user_id,patient_no,name,gender,phone,id_card_last4,is_self,relation)
                VALUES(?,?,?,?,1,?,? ,1,'SELF')
                """, patientId, userId, "P" + userId, realName, phone, body.getOrDefault("idCardLast4", ""));
        return R.ok(Map.of("userId", userId, "patientId", patientId));
    }

    @PostMapping("/login")
    public R login(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String password = body.get("password");
        Map<String, Object> u;
        try {
            u = jdbc.queryForMap("""
                    SELECT id,username,password,real_name,role,status
                    FROM sys_user WHERE username=? AND is_deleted=0
                    """, username);
        } catch (Exception e) {
            throw new BizException(40100, "用户名或密码错误");
        }
        if (((Number) u.get("status")).intValue() != 1) throw new BizException(40301, "账号已被禁用");
        if (!encoder.matches(password, String.valueOf(u.get("password")))) {
            throw new BizException(40100, "用户名或密码错误");
        }
        long userId = ((Number) u.get("id")).longValue();
        int role = ((Number) u.get("role")).intValue();
        jdbc.update("UPDATE sys_user SET last_login_time=NOW() WHERE id=?", userId);
        String token = jwt.create(userId, username, role);

        Long patientId = null;
        Long doctorId = null;
        if (role == 1) {
            try { patientId = jdbc.queryForObject("SELECT id FROM patient WHERE account_user_id=? LIMIT 1", Long.class, userId); }
            catch (Exception ignored) {}
        } else if (role == 2) {
            try { doctorId = jdbc.queryForObject("SELECT id FROM doctor WHERE user_id=? LIMIT 1", Long.class, userId); }
            catch (Exception ignored) {}
        }
        return R.ok(Map.of(
                "token", token,
                "userId", userId,
                "username", username,
                "realName", u.get("real_name"),
                "role", role,
                "patientId", patientId == null ? 0 : patientId,
                "doctorId", doctorId == null ? 0 : doctorId
        ));
    }

    @GetMapping("/me")
    public R me(@RequestAttribute(CurrentUser.ATTR) CurrentUser user) {
        Map<String, Object> data = new java.util.HashMap<>();
        data.put("userId", user.userId());
        data.put("username", user.username());
        data.put("role", user.role());
        if (user.isPatient()) {
            data.put("patientId", jdbc.queryForObject(
                    "SELECT id FROM patient WHERE account_user_id=? LIMIT 1", Long.class, user.userId()));
        }
        if (user.isDoctor()) {
            data.put("doctorId", jdbc.queryForObject(
                    "SELECT id FROM doctor WHERE user_id=? LIMIT 1", Long.class, user.userId()));
        }
        return R.ok(data);
    }

    @PostMapping("/logout")
    public R logout(@RequestHeader(value = "Authorization", required = false) String auth) {
        if (auth != null && auth.startsWith("Bearer ")) {
            try {
                var claims = jwt.parse(auth.substring(7));
                // 注销黑名单 TTL 与令牌剩余有效期一致；此处简单写入，网关/拦截器读取。
                // 剩余时间由 JWT exp 计算，避免引入额外配置。
                long ttl = Math.max(1, claims.getExpiration().getTime() - System.currentTimeMillis());
                redis.opsForValue().set("hospital:token:black:" + claims.getId(), "1",
                        ttl, TimeUnit.MILLISECONDS);
            } catch (Exception ignored) {}
        }
        return R.ok();
    }
}
