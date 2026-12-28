package com.hbut.hospital.schedule;

import com.hbut.hospital.common.R;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;

@RestController
@RequestMapping("/api")
public class CatalogController {

    private final JdbcTemplate jdbc;

    public CatalogController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/departments")
    public R departments() {
        return R.ok(jdbc.queryForList("""
                SELECT id, code, name, category, location, intro, status
                FROM department WHERE status=1 ORDER BY code
                """));
    }

    @GetMapping("/doctors")
    public R doctors(@RequestParam(required = false) Long departmentId,
                     @RequestParam(required = false) String keyword) {
        StringBuilder sql = new StringBuilder("""
                SELECT d.id, d.doctor_no, d.name, d.title, d.specialty,
                       d.department_id, dep.name AS department_name
                FROM doctor d JOIN department dep ON dep.id=d.department_id
                WHERE d.status=1 AND d.is_deleted=0
                """);
        java.util.List<Object> args = new java.util.ArrayList<>();
        if (departmentId != null) {
            sql.append(" AND d.department_id=?");
            args.add(departmentId);
        }
        if (keyword != null && !keyword.isBlank()) {
            sql.append(" AND (d.name LIKE ? OR d.specialty LIKE ?)");
            String like = "%" + keyword.trim() + "%";
            args.add(like);
            args.add(like);
        }
        sql.append(" ORDER BY d.doctor_no");
        return R.ok(jdbc.queryForList(sql.toString(), args.toArray()));
    }

    @GetMapping("/schedules")
    public R schedules(@RequestParam(required = false) Long departmentId,
                       @RequestParam(required = false) Long doctorId,
                       @RequestParam(required = false) String startDate,
                       @RequestParam(required = false) String endDate) {
        LocalDate start = startDate == null ? LocalDate.now() : LocalDate.parse(startDate);
        LocalDate end = endDate == null ? start.plusDays(7) : LocalDate.parse(endDate);
        StringBuilder sql = new StringBuilder("""
                SELECT s.id, s.doctor_id, s.department_id, s.work_date, s.period,
                       s.start_time, s.end_time, s.status,
                       doc.name AS doctor_name, doc.title,
                       dep.name AS department_name,
                       COALESCE(SUM(q.remain),0) AS remain,
                       COALESCE(SUM(q.quota_total),0) AS quota_total
                FROM doctor_schedule s
                JOIN doctor doc ON doc.id=s.doctor_id
                JOIN department dep ON dep.id=s.department_id
                LEFT JOIN slot_quota q ON q.schedule_id=s.id
                WHERE s.work_date BETWEEN ? AND ?
                """);
        java.util.List<Object> args = new java.util.ArrayList<>();
        args.add(start);
        args.add(end);
        if (departmentId != null) {
            sql.append(" AND s.department_id=?");
            args.add(departmentId);
        }
        if (doctorId != null) {
            sql.append(" AND s.doctor_id=?");
            args.add(doctorId);
        }
        sql.append(" GROUP BY s.id ORDER BY s.work_date,s.period,doc.name");
        return R.ok(jdbc.queryForList(sql.toString(), args.toArray()));
    }

    @GetMapping("/schedules/{id}/slots")
    public R slots(@PathVariable Long id) {
        return R.ok(jdbc.queryForList("""
                SELECT id, schedule_id, slot_no, quota_total, remain, status
                FROM slot_quota WHERE schedule_id=? ORDER BY slot_no
                """, id));
    }

    @GetMapping("/dicts/{type}")
    public R dict(@PathVariable String type) {
        return R.ok(jdbc.queryForList("""
                SELECT dict_code AS code, dict_label AS label, sort_no
                FROM dict_item WHERE dict_type=? AND enabled=1 ORDER BY sort_no
                """, type));
    }
}
