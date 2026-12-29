package com.hbut.hospital.stats;

import com.hbut.hospital.common.R;
import com.hbut.hospital.common.RequireRole;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/stats")
@RequireRole(3)
public class StatsController {

    private final JdbcTemplate jdbc;

    public StatsController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/overview")
    public R overview() {
        Map<String, Object> summary = jdbc.queryForMap("""
                SELECT
                  (SELECT COUNT(*) FROM patient) AS patientCount,
                  (SELECT COUNT(*) FROM doctor WHERE status=1) AS doctorCount,
                  (SELECT COUNT(*) FROM department WHERE status=1) AS departmentCount,
                  (SELECT COUNT(*) FROM appointment) AS appointmentCount,
                  (SELECT COUNT(*) FROM appointment WHERE status='CREATED') AS waitingCount,
                  (SELECT COUNT(*) FROM appointment WHERE status='VISITED') AS visitedCount,
                  (SELECT COUNT(*) FROM appointment WHERE status IN ('CANCELLED','NO_SHOW')) AS abnormalCount
                """);
        var trend = jdbc.queryForList("""
                SELECT work_date AS date,
                       COUNT(*) AS total,
                       SUM(status='VISITED') AS visited,
                       SUM(status IN ('CANCELLED','NO_SHOW')) AS abnormal
                FROM appointment
                WHERE work_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
                GROUP BY work_date ORDER BY work_date
                """);
        var status = jdbc.queryForList("""
                SELECT status AS name, COUNT(*) AS value
                FROM appointment GROUP BY status
                """);
        var departments = jdbc.queryForList("""
                SELECT d.name AS name, COUNT(a.id) AS value
                FROM department d LEFT JOIN appointment a ON a.department_id=d.id
                GROUP BY d.id,d.name ORDER BY value DESC LIMIT 8
                """);
        return R.ok(Map.of("summary", summary, "trend", trend, "status", status, "departments", departments));
    }
}
