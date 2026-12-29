package com.hbut.hospital.doctor;

import com.hbut.hospital.common.CurrentUser;
import com.hbut.hospital.common.IdWorker;
import com.hbut.hospital.common.R;
import com.hbut.hospital.common.RequireRole;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/doctor")
@RequireRole(2)
public class DoctorController {

    private final JdbcTemplate jdbc;
    private final IdWorker ids;

    public DoctorController(JdbcTemplate jdbc, IdWorker ids) {
        this.jdbc = jdbc;
        this.ids = ids;
    }

    @GetMapping("/appointments")
    public R appointments(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                          @RequestParam(required = false) String date,
                          @RequestParam(required = false) String status) {
        Long doctorId = doctorId(user.userId());
        StringBuilder sql = new StringBuilder("""
                SELECT a.id,a.appointment_no,a.status,a.work_date,a.period,a.slot_no,
                       p.name AS patient_name,p.gender,p.id_card_last4,
                       a.condition_cipher IS NOT NULL AS has_condition,
                       a.check_in_time,a.call_time
                FROM appointment a JOIN patient p ON p.id=a.patient_id
                WHERE a.doctor_id=?
                """);
        java.util.List<Object> args = new java.util.ArrayList<>();
        args.add(doctorId);
        if (date != null && !date.isBlank()) { sql.append(" AND a.work_date=?"); args.add(date); }
        if (status != null && !status.isBlank()) { sql.append(" AND a.status=?"); args.add(status); }
        sql.append(" ORDER BY a.work_date,a.period,a.slot_no");
        return R.ok(jdbc.queryForList(sql.toString(), args.toArray()));
    }

    @PostMapping("/visits")
    public R createVisit(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                         @RequestBody Map<String, Object> body) {
        String appointmentNo = String.valueOf(body.get("appointmentNo"));
        Map<String, Object> apt = jdbc.queryForMap(
                "SELECT id,patient_id,doctor_id,status FROM appointment WHERE appointment_no=?", appointmentNo);
        if (((Number) apt.get("doctor_id")).longValue() != doctorId(user.userId())) {
            return R.fail(40300, "只能书写本人接诊记录");
        }
        long id = ids.nextId();
        jdbc.update("""
                INSERT INTO visit_record
                (id,appointment_id,patient_id,doctor_id,diagnosis,advice,prescription,visit_time)
                VALUES(?,?,?,?,?,?,?,NOW())
                """, id, apt.get("id"), apt.get("patient_id"), apt.get("doctor_id"),
                String.valueOf(body.getOrDefault("diagnosis", "")),
                String.valueOf(body.getOrDefault("advice", "")),
                String.valueOf(body.getOrDefault("prescription", "")));
        jdbc.update("UPDATE appointment SET status='VISITED',visit_time=NOW() WHERE id=? AND status IN ('IN_PROGRESS','CHECKED_IN')",
                apt.get("id"));
        return R.ok(Map.of("visitId", id));
    }

    @GetMapping("/visits")
    public R visits(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                    @RequestParam(required = false) String date,
                    @RequestParam(required = false) String keyword) {
        Long doctorId = doctorId(user.userId());
        StringBuilder sql = new StringBuilder("""
                SELECT a.appointment_no,a.work_date,a.period,a.slot_no,a.visit_time,
                       p.name AS patient_name,p.gender,
                       d.name AS department_name,
                       v.diagnosis,v.advice,v.prescription
                FROM visit_record v
                JOIN appointment a ON a.id=v.appointment_id
                JOIN patient p ON p.id=v.patient_id
                LEFT JOIN department d ON d.id=a.department_id
                WHERE v.doctor_id=?
                """);
        java.util.List<Object> args = new java.util.ArrayList<>();
        args.add(doctorId);
        if (date != null && !date.isBlank()) {
            sql.append(" AND a.work_date=?");
            args.add(date);
        }
        if (keyword != null && !keyword.isBlank()) {
            sql.append(" AND p.name LIKE ?");
            args.add("%" + keyword.trim() + "%");
        }
        sql.append(" ORDER BY v.visit_time DESC, a.work_date DESC, a.slot_no DESC");
        return R.ok(jdbc.queryForList(sql.toString(), args.toArray()));
    }

    @GetMapping("/visits/{appointmentNo}")
    public R visit(@PathVariable String appointmentNo) {
        return R.ok(jdbc.queryForList("""
                SELECT v.* FROM visit_record v
                JOIN appointment a ON a.id=v.appointment_id
                WHERE a.appointment_no=?
                """, appointmentNo));
    }

    private Long doctorId(Long userId) {
        return jdbc.queryForObject("SELECT id FROM doctor WHERE user_id=?", Long.class, userId);
    }
}
