package com.hbut.hospital.common;

import org.springframework.stereotype.Component;

/** 轻量雪花式 ID：41 位时间 + 10 位机器 + 12 位序列。课程单实例足够。 */
@Component
public class IdWorker {
    private static final long EPOCH = 1767225600000L; // 2026-01-01
    private long workerId = 1L;
    private long sequence = 0L;
    private long lastTimestamp = -1L;

    public synchronized long nextId() {
        long now = System.currentTimeMillis();
        if (now < lastTimestamp) throw new IllegalStateException("时钟回拨，无法生成ID");
        if (now == lastTimestamp) {
            sequence = (sequence + 1) & 4095;
            if (sequence == 0) now = waitNext(lastTimestamp);
        } else {
            sequence = 0L;
        }
        lastTimestamp = now;
        return ((now - EPOCH) << 22) | (workerId << 12) | sequence;
    }

    private long waitNext(long last) {
        long t = System.currentTimeMillis();
        while (t <= last) t = System.currentTimeMillis();
        return t;
    }
}
