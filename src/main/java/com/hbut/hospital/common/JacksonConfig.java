package com.hbut.hospital.common;

import com.fasterxml.jackson.core.JsonGenerator;
import com.fasterxml.jackson.databind.JsonSerializer;
import com.fasterxml.jackson.databind.SerializerProvider;
import com.fasterxml.jackson.databind.module.SimpleModule;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.io.IOException;
import java.math.BigInteger;

/**
 * 全局 JSON 数值处理。
 *
 * 雪花算法生成的主键是 18 位整数，超过 JavaScript Number.MAX_SAFE_INTEGER
 * （2^53-1），直接以 JSON 数字返回会在浏览器端发生精度丢失，导致按 ID
 * 查询医师、生成排班、预约号源时出现“记录不存在”。
 *
 * 这里仅把超出安全整数范围的整型（Long / BigInteger）序列化为字符串；
 * 普通计数、状态和小 ID 仍输出为数字，避免影响 ECharts 等数值组件。
 */
@Configuration
public class JacksonConfig {

    private static final long JS_MAX_SAFE_INTEGER = 9007199254740991L;
    private static final BigInteger JS_MAX_SAFE = BigInteger.valueOf(JS_MAX_SAFE_INTEGER);

    @Bean
    public SimpleModule safeLongModule() {
        SimpleModule module = new SimpleModule("safe-long");

        JsonSerializer<Long> longSerializer = new JsonSerializer<>() {
            @Override
            public void serialize(Long value, JsonGenerator gen, SerializerProvider serializers)
                    throws IOException {
                if (value == null) {
                    gen.writeNull();
                } else if (value > JS_MAX_SAFE_INTEGER || value < -JS_MAX_SAFE_INTEGER) {
                    gen.writeString(value.toString());
                } else {
                    gen.writeNumber(value);
                }
            }
        };

        JsonSerializer<BigInteger> bigIntegerSerializer = new JsonSerializer<>() {
            @Override
            public void serialize(BigInteger value, JsonGenerator gen, SerializerProvider serializers)
                    throws IOException {
                if (value == null) {
                    gen.writeNull();
                } else if (value.abs().compareTo(JS_MAX_SAFE) > 0) {
                    gen.writeString(value.toString());
                } else {
                    gen.writeNumber(value);
                }
            }
        };

        module.addSerializer(Long.class, longSerializer);
        module.addSerializer(Long.TYPE, longSerializer);
        module.addSerializer(BigInteger.class, bigIntegerSerializer);
        return module;
    }
}
