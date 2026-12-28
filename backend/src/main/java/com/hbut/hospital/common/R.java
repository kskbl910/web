package com.hbut.hospital.common;

import java.util.LinkedHashMap;
import java.util.Map;

/** 统一响应体：code=0 成功。 */
public class R extends LinkedHashMap<String, Object> {
    public static R ok() { return ok(null); }

    public static R ok(Object data) {
        R r = new R();
        r.put("code", 0);
        r.put("message", "success");
        r.put("data", data);
        return r;
    }

    public static R fail(int code, String message) {
        R r = new R();
        r.put("code", code);
        r.put("message", message);
        r.put("data", null);
        return r;
    }

    public R page(Object records, long total, long page, long size) {
        Map<String, Object> p = new LinkedHashMap<>();
        p.put("records", records);
        p.put("total", total);
        p.put("page", page);
        p.put("size", size);
        put("data", p);
        return this;
    }
}
