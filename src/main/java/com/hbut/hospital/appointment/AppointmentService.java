package com.hbut.hospital.appointment;

import com.hbut.hospital.common.AesUtil;
import com.hbut.hospital.common.BizException;
import com.hbut.hospital.common.IdWorker;
import org.springframework.core.io.ClassPathResource;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@Service
public class AppointmentService {

    private final JdbcTemplate jdbc;
    private final StringRedisTemplate redis;
    private final IdWorker ids;
    private final AesUtil aes;
    private final TransactionTemplate tx;
    private final DefaultRedisScript<Long> lockScript;

    public AppointmentService(JdbcTemplate jdbc, StringRedisTemplate redis,
                              IdWorker ids, AesUtil aes, TransactionTemplate tx) {
        this.jdbc = jdbc;
        this.redis = redis;
        this.ids = ids;
        this.aes = aes;
        this.tx = tx;
        this.lockScript = new DefaultRedisScript<>();
        this.lockScript.setLocation(new ClassPathResource("lua/slot_lock.lua"));
        this.lockScript.setResultType(Long.class);
    }

    public Map<String, Object> book(Long patientId, Long slotId, String condition, String idemKey) {
        if (patientId == null || slotId == null) throw new BizException("就诊人与号源不能为空");

        Map<String, Object> patient;
        try {
            patient = jdbc.queryForMap("SELECT id,account_user_id,no_show_count,restrict_until FROM patient WHERE id=?", patientId);
        } catch (Exception e) {
            throw new BizException(40401, "就诊人不存在");
        }
        Object until = patient.get("restrict_until");
        if (until instanceof LocalDateTime t && t.isAfter(LocalDateTime.now())) {
            throw new BizException(40302, "因多次爽约，预约权限暂停至 " + t);
        }

        if (idemKey != null && !idemKey.isBlank()) {
            List<Map<String, Object>> exist = jdbc.queryForList(
                    "SELECT appointment_no FROM appointment WHERE idempotency_key=? AND patient_id=?",
                    idemKey, patientId);
            if (!exist.isEmpty()) {
                return Map.of("appointmentNo", exist.get(0).get("appointment_no"), "idempotent", true);
            }
        }

        Map<String, Object> slot;
        try {
            slot = jdbc.queryForMap("""
                    SELECT q.id AS slot_id,q.schedule_id,q.slot_no,q.remain,q.status,
                           s.doctor_id,s.department_id,s.work_date,s.period,s.status AS schedule_status
                    FROM slot_quota q JOIN doctor_schedule s ON s.id=q.schedule_id
                    WHERE q.id=?
                    """, slotId);
        } catch (Exception e) {
            throw new BizException(40402, "号源不存在");
        }
        if (!"OPEN".equals(String.valueOf(slot.get("schedule_status")))
                || !"OPEN".equals(String.valueOf(slot.get("status")))) {
            throw new BizException(40903, "该时段已停诊或关闭");
        }

        String stockKey = "hospital:slot:stock:" + slotId;
        Long remain = redis.execute(lockScript, List.of(stockKey));
        if (remain != null && remain == -2L) {
            Integer dbRemain = jdbc.queryForObject("SELECT remain FROM slot_quota WHERE id=?", Integer.class, slotId);
            redis.opsForValue().setIfAbsent(stockKey, String.valueOf(dbRemain == null ? 0 : dbRemain));
            remain = redis.execute(lockScript, List.of(stockKey));
        }
        if (remain == null || remain == -1L) {
            throw new BizException(30001, "号源已满，请选择其他时段");
        }

        long appointmentId = ids.nextId();
        String appointmentNo = "AD" + LocalDate.now().toString().replace("-", "")
                + String.format("%08d", appointmentId % 100_000_000L);
        String cipher = aes.encrypt(condition);
        Long accountId = ((Number) patient.get("account_user_id")).longValue();

        try {
            tx.executeWithoutResult(status -> {
                int updated = jdbc.update("""
                        UPDATE slot_quota
                        SET remain=remain-1, version=version+1
                        WHERE id=? AND remain>0 AND status='OPEN'
                        """, slotId);
                if (updated != 1) throw new BizException(30002, "号源并发冲突，请重试");

                jdbc.update("""
                        INSERT INTO appointment
                        (id,appointment_no,patient_id,slot_id,schedule_id,doctor_id,department_id,
                         work_date,period,slot_no,fee,status,idempotency_key,condition_cipher,source,book_time)
                        VALUES(?,?,?,?,?,?,?,?,?,?,0,'CREATED',?,?,1,NOW())
                        """,
                        appointmentId, appointmentNo, patientId, slotId,
                        ((Number) slot.get("schedule_id")).longValue(),
                        ((Number) slot.get("doctor_id")).longValue(),
                        ((Number) slot.get("department_id")).longValue(),
                        slot.get("work_date"), ((Number) slot.get("period")).intValue(),
                        ((Number) slot.get("slot_no")).intValue(), idemKey, cipher);

                jdbc.update("""
                        INSERT INTO slot_occupancy
                        (id,schedule_id,slot_id,appointment_id,patient_id,occupy_time,status)
                        VALUES(?,?,?,?,?,NOW(),'OCCUPIED')
                        """, ids.nextId(), ((Number) slot.get("schedule_id")).longValue(),
                        slotId, appointmentId, patientId);

                jdbc.update("""
                        INSERT INTO notification(id,receiver_id,receiver_role,title,content,type,biz_id,read_flag)
                        VALUES(?,?,1,'预约成功',?,1,?,0)
                        """, ids.nextId(), accountId,
                        "您已成功预约 " + slot.get("work_date") + " 时段，预约单号 " + appointmentNo,
                        appointmentId);
            });
        } catch (Exception e) {
            redis.opsForValue().increment(stockKey);
            if (e instanceof BizException be) throw be;
            String root = rootMessage(e);
            if (root != null && root.contains("uk_apt_patient_slot")) {
                throw new BizException(40901, "同一就诊人不能重复预约该号源，请选择其他号序");
            }
            if (root != null && root.contains("uk_apt_active_day")) {
                throw new BizException(40904, "同一就诊人同一科室同一天已有有效预约");
            }
            throw new BizException(40904, "预约失败，请检查号源或同日预约规则：" + root);
        }
        return Map.of("appointmentNo", appointmentNo, "remain", remain, "status", "CREATED");
    }

    public void cancel(Long patientId, String appointmentNo, String reason) {
        Map<String, Object> apt = getOwnedAppointment(patientId, appointmentNo);
        if (!"CREATED".equals(apt.get("status"))) throw new BizException(40905, "当前状态不可取消");
        Long slotId = ((Number) apt.get("slot_id")).longValue();
        Long appointmentId = ((Number) apt.get("id")).longValue();
        tx.executeWithoutResult(s -> {
            int n = jdbc.update("""
                    UPDATE appointment SET status='CANCELLED', cancel_reason=?
                    WHERE id=? AND status='CREATED'
                    """, reason == null ? "患者取消" : reason, appointmentId);
            if (n != 1) throw new BizException(40906, "取消失败，状态已变化");
            jdbc.update("UPDATE slot_quota SET remain=remain+1,version=version+1 WHERE id=?", slotId);
            jdbc.update("UPDATE slot_occupancy SET status='RELEASED',release_time=NOW() WHERE appointment_id=?", appointmentId);
        });
        redis.opsForValue().increment("hospital:slot:stock:" + slotId);
        Long accountId = jdbc.queryForObject("SELECT account_user_id FROM patient WHERE id=?", Long.class, patientId);
        notify(accountId, "预约已取消", "预约单 " + appointmentNo + " 已取消，号源已回池。", 2, appointmentId);
    }

    public Map<String, Object> reschedule(Long patientId, String oldNo, Long newSlotId) {
        cancel(patientId, oldNo, "改约释放原号");
        return book(patientId, newSlotId, null, null);
    }

    public void changeStatus(String appointmentNo, String event) {
        Map<String, Object> apt = jdbc.queryForMap("SELECT id,status FROM appointment WHERE appointment_no=?", appointmentNo);
        String current = String.valueOf(apt.get("status"));
        String target = switch (event) {
            case "CHECK_IN" -> "CHECKED_IN";
            case "CALL", "START" -> "IN_PROGRESS";
            case "COMPLETE" -> "VISITED";
            case "NO_SHOW" -> "NO_SHOW";
            default -> throw new BizException("未知状态事件：" + event);
        };
        String timeColumn = switch (target) {
            case "CHECKED_IN" -> "check_in_time";
            case "IN_PROGRESS" -> "call_time";
            case "VISITED" -> "visit_time";
            default -> null;
        };
        int updated;
        if (timeColumn != null) {
            updated = jdbc.update("UPDATE appointment SET status=?," + timeColumn + "=NOW() WHERE id=? AND status=?",
                    target, apt.get("id"), current);
        } else {
            updated = jdbc.update("UPDATE appointment SET status=? WHERE id=? AND status=?",
                    target, apt.get("id"), current);
        }
        if (updated != 1) throw new BizException(40907, "非法状态迁移：" + current + " -> " + target);
        if ("NO_SHOW".equals(target)) {
            jdbc.update("""
                    UPDATE patient p JOIN appointment a ON a.patient_id=p.id
                    SET p.no_show_count=p.no_show_count+1,
                        p.restrict_until=CASE WHEN p.no_show_count+1>=3
                            THEN DATE_ADD(NOW(), INTERVAL 7 DAY) ELSE p.restrict_until END
                    WHERE a.id=?
                    """, apt.get("id"));
        }
    }

    public List<Map<String, Object>> mine(Long patientId, String status) {
        String sql = """
                SELECT a.appointment_no,a.status,a.work_date,a.period,a.slot_no,a.book_time,
                       a.department_id,d.name AS department_name,doc.name AS doctor_name,
                       a.cancel_reason,a.condition_cipher IS NOT NULL AS has_condition
                FROM appointment a
                JOIN department d ON d.id=a.department_id
                JOIN doctor doc ON doc.id=a.doctor_id
                WHERE a.patient_id=?
                """;
        if (status != null && !status.isBlank()) sql += " AND a.status='" + status.replace("'", "") + "'";
        sql += " ORDER BY a.book_time DESC";
        return jdbc.queryForList(sql, patientId);
    }

    public Map<String, Object> detail(Long patientId, String appointmentNo) {
        Map<String, Object> a = getOwnedAppointment(patientId, appointmentNo);
        a.put("condition_text", aes.decrypt((String) a.get("condition_cipher")));
        a.remove("condition_cipher");
        return a;
    }

    private Map<String, Object> getOwnedAppointment(Long patientId, String no) {
        try {
            Map<String, Object> a = jdbc.queryForMap("SELECT * FROM appointment WHERE appointment_no=?", no);
            if (((Number) a.get("patient_id")).longValue() != patientId) {
                throw new BizException(40300, "不能操作他人预约单");
            }
            return a;
        } catch (BizException e) {
            throw e;
        } catch (Exception e) {
            throw new BizException(40404, "预约单不存在");
        }
    }

    private void notify(Long userId, String title, String content, int type, Long bizId) {
        if (userId == null) return;
        jdbc.update("""
                INSERT INTO notification(id,receiver_id,receiver_role,title,content,type,biz_id,read_flag)
                VALUES(?,?,1,?,?,?,?,0)
                """, ids.nextId(), userId, title, content, type, bizId);
    }

    private String rootMessage(Throwable e) {
        Throwable c = e;
        while (c.getCause() != null && c.getCause() != c) c = c.getCause();
        return c.getMessage() == null ? e.getMessage() : c.getMessage();
    }
}
