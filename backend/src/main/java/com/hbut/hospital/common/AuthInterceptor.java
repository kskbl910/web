package com.hbut.hospital.common;

import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

import java.util.Arrays;

@Component
public class AuthInterceptor implements HandlerInterceptor {

    private final JwtUtil jwtUtil;
    private final StringRedisTemplate redis;

    public AuthInterceptor(JwtUtil jwtUtil, StringRedisTemplate redis) {
        this.jwtUtil = jwtUtil;
        this.redis = redis;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) return true;
        String auth = request.getHeader("Authorization");
        if (auth == null || !auth.startsWith("Bearer ")) {
            response.setStatus(401);
            response.setContentType("application/json;charset=UTF-8");
            response.getWriter().write("{\"code\":40100,\"message\":\"未登录或令牌缺失\",\"data\":null}");
            return false;
        }
        try {
            Claims c = jwtUtil.parse(auth.substring(7));
            String jti = c.getId();
            if (Boolean.TRUE.equals(redis.hasKey("hospital:token:black:" + jti))) {
                response.setStatus(401);
                response.getWriter().write("{\"code\":40101,\"message\":\"令牌已注销\",\"data\":null}");
                return false;
            }
            CurrentUser user = new CurrentUser(
                    Long.valueOf(c.getSubject()),
                    String.valueOf(c.get("username")),
                    ((Number) c.get("role")).intValue());
            request.setAttribute(CurrentUser.ATTR, user);

            if (handler instanceof HandlerMethod hm) {
                RequireRole rr = hm.getMethodAnnotation(RequireRole.class);
                if (rr == null) rr = hm.getBeanType().getAnnotation(RequireRole.class);
                if (rr != null && Arrays.stream(rr.value()).noneMatch(r -> r == user.role())) {
                    response.setStatus(403);
                    response.setContentType("application/json;charset=UTF-8");
                    response.getWriter().write("{\"code\":40300,\"message\":\"无权访问该资源\",\"data\":null}");
                    return false;
                }
            }
            return true;
        } catch (Exception e) {
            response.setStatus(401);
            response.setContentType("application/json;charset=UTF-8");
            response.getWriter().write("{\"code\":40102,\"message\":\"令牌无效或已过期\",\"data\":null}");
            return false;
        }
    }
}
