package com.hbut.hospital.admin;

import com.hbut.hospital.common.BizException;
import com.hbut.hospital.common.IdWorker;
import com.hbut.hospital.common.R;
import com.hbut.hospital.common.RequireRole;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/admin")
@RequireRole(3)
public class AdminController {

    private final JdbcTemplate jdbc;
    private final IdWorker ids;
    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();

    public AdminController(JdbcTemplate jdbc, IdWorker ids) {
        this.jdbc = jdbc;
        this.ids = ids;
    }

    @GetMapping("/appointments")
    public R appointments(@RequestParam(required = false) String status,
                          @RequestParam(required = false) String date,
                          @RequestParam(required = false) String keyword) {
        StringBuilder sql = new StringBuilder("""
                SELECT a.appointment_no,a.status,a.work_date,a.period,a.slot_no,a.book_time,
                       p.name AS patient_name,doc.name AS doctor_name,d.name AS department_name
                FROM appointment a
                JOIN patient p ON p.id=a.patient_id
                JOIN doctor doc ON doc.id=a.doctor_id
                JOIN department d ON d.id=a.department_id
                WHERE 1=1
                """);
        List<Object> args = new java.util.ArrayList<>();
        if (status != null && !status.isBlank()) { sql.append(" AND a.status=?"); args.add(status); }
        if (date != null && !date.isBlank()) { sql.append(" AND a.work_date=?"); args.add(date); }
        if (keyword != null && !keyword.isBlank()) {
            sql.append(" AND (a.appointment_no LIKE ? OR p.name LIKE ? OR doc.name LIKE ?)");
            String like = "%" + keyword.trim() + "%";
            args.add(like); args.add(like); args.add(like);
        }
        sql.append(" ORDER BY a.book_time DESC LIMIT 300");
        return R.ok(jdbc.queryForList(sql.toString(), args.toArray()));
    }

    @GetMapping("/users")
    public R users(@RequestParam(required = false) Integer role) {
        String sql = """
                SELECT id,username,real_name,phone,role,status,last_login_time,create_time
                FROM sys_user WHERE is_deleted=0
                """ + (role == null ? "" : " AND role=?") + " ORDER BY id";
        return role == null ? R.ok(jdbc.queryForList(sql)) : R.ok(jdbc.queryForList(sql, role));
    }

    @PutMapping("/users/{id}/status")
    public R userStatus(@PathVariable Long id, @RequestBody Map<String, Object> body) {
        int status = Integer.parseInt(String.valueOf(body.get("status")));
        jdbc.update("UPDATE sys_user SET status=? WHERE id=?", status, id);
        return R.ok();
    }

    @PostMapping("/doctors")
    @Transactional
    public R createDoctor(@RequestBody Map<String, Object> body) {
        String username = trim(body.get("username"));
        String password = trim(body.get("password"));
        String name = trim(body.get("name"));
        String phone = trim(body.get("phone"));
        String doctorNo = trim(body.get("doctorNo"));
        String title = trim(body.get("title"));
        String specialty = trim(body.get("specialty"));
        Object departmentIdRaw = body.get("departmentId");
        int gender = body.get("gender") == null ? 1 : Integer.parseInt(String.valueOf(body.get("gender")));

        if (username == null || username.length() < 3) {
            throw new BizException("登录账号至少3位");
        }
        if (password == null || password.length() < 6) {
            password = "123456";
        }
        if (name == null || name.isBlank()) {
            throw new BizException("医师姓名不能为空");
        }
        if (doctorNo == null || doctorNo.isBlank()) {
            throw new BizException("医师工号不能为空");
        }
        if (title == null || title.isBlank()) {
            throw new BizException("请选择职称");
        }
        if (departmentIdRaw == null || String.valueOf(departmentIdRaw).isBlank()) {
            throw new BizException("请选择所属科室");
        }
        long departmentId = Long.parseLong(String.valueOf(departmentIdRaw));

        Long deptCount = jdbc.queryForObject(
                "SELECT COUNT(*) FROM department WHERE id=? AND status=1", Long.class, departmentId);
        if (deptCount == null || deptCount == 0) {
            throw new BizException("所属科室不存在或已停用");
        }

        Long userCount = jdbc.queryForObject(
                "SELECT COUNT(*) FROM sys_user WHERE username=? OR (? IS NOT NULL AND phone=?)",
                Long.class, username, phone, phone);
        if (userCount != null && userCount > 0) {
            throw new BizException(40902, "登录账号或手机号已存在");
        }
        Long noCount = jdbc.queryForObject(
                "SELECT COUNT(*) FROM doctor WHERE doctor_no=?", Long.class, doctorNo);
        if (noCount != null && noCount > 0) {
            throw new BizException(40902, "医师工号已存在");
        }

        long userId = ids.nextId();
        long doctorId = ids.nextId();
        jdbc.update("""
                INSERT INTO sys_user(id,username,password,real_name,phone,role,status)
                VALUES(?,?,?,?,?,2,1)
                """, userId, username, encoder.encode(password), name, phone);
        jdbc.update("""
                INSERT INTO doctor(id,user_id,doctor_no,name,gender,title,department_id,specialty,status)
                VALUES(?,?,?,?,?,?,?,?,1)
                """, doctorId, userId, doctorNo, name, gender, title, departmentId, specialty);
        return R.ok(Map.of("userId", userId, "doctorId", doctorId, "username", username));
    }

    private String trim(Object value) {
        if (value == null) return null;
        String s = String.valueOf(value).trim();
        return s.isEmpty() ? null : s;
    }

    @PostMapping("/departments")
    public R saveDepartment(@RequestBody Map<String, Object> b) {
        Object id = b.get("id");
        if (id == null || String.valueOf(id).isBlank()) {
            long newId = ids.nextId();
            jdbc.update("""
                    INSERT INTO department(id,code,name,category,location,intro,status)
                    VALUES(?,?,?,?,?,?,1)
                    """, newId, b.get("code"), b.get("name"), b.get("category"),
                    b.get("location"), b.get("intro"));
            return R.ok(Map.of("id", newId));
        }
        jdbc.update("""
                UPDATE department SET code=?,name=?,category=?,location=?,intro=?
                WHERE id=?
                """, b.get("code"), b.get("name"), b.get("category"),
                b.get("location"), b.get("intro"), id);
        return R.ok();
    }

    @PostMapping("/schedules/generate")
    @Transactional
    public R generateSchedules(@RequestBody Map<String, Object> body) {
        Long doctorId = Long.valueOf(String.valueOf(body.get("doctorId")));
        LocalDate start = LocalDate.parse(String.valueOf(body.getOrDefault("startDate", LocalDate.now())));
        int days = Integer.parseInt(String.valueOf(body.getOrDefault("days", 7)));
        int quotaPerPeriod = Integer.parseInt(String.valueOf(body.getOrDefault("quota", 20)));
        List<Integer> periods = body.get("periods") instanceof List<?> list
                ? list.stream().map(x -> Integer.parseInt(String.valueOf(x))).toList()
                : List.of(1, 2);

        List<Map<String, Object>> doctorRows = jdbc.queryForList(
                "SELECT id,department_id FROM doctor WHERE id=?", doctorId);
        if (doctorRows.isEmpty()) {
            throw new BizException("所选医师不存在或已被删除，请刷新医师列表后重新选择");
        }
        Map<String, Object> doctor = doctorRows.get(0);
        int created = 0;
        for (int d = 0; d < days; d++) {
            LocalDate date = start.plusDays(d);
            for (Integer period : periods) {
                List<Long> exists = jdbc.queryForList(
                        "SELECT id FROM doctor_schedule WHERE doctor_id=? AND work_date=? AND period=?",
                        Long.class, doctorId, date, period);
                Long scheduleId;
                if (!exists.isEmpty()) {
                    scheduleId = exists.get(0);
                } else {
                    scheduleId = ids.nextId();
                    String startTime = period == 1 ? "08:30:00" : "14:00:00";
                    String endTime = period == 1 ? "11:30:00" : "17:00:00";
                    jdbc.update("""
                            INSERT INTO doctor_schedule
                            (id,doctor_id,department_id,work_date,period,start_time,end_time,status)
                            VALUES(?,?,?,?,?,?,?,'OPEN')
                            """, scheduleId, doctorId, doctor.get("department_id"),
                            date, period, startTime, endTime);
                    created++;
                }
                Integer slotCount = jdbc.queryForObject(
                        "SELECT COUNT(*) FROM slot_quota WHERE schedule_id=?", Integer.class, scheduleId);
                if (slotCount == null || slotCount == 0) {
                    // 每个号序对应一个可预约名额：quota_total=remain=1，
                    // 与种子数据及患者端“按号序选择”的模型保持一致。
                    for (int n = 1; n <= quotaPerPeriod; n++) {
                        jdbc.update("""
                                INSERT INTO slot_quota
                                (id,schedule_id,slot_no,quota_total,remain,version,status)
                                VALUES(?,?,?,1,1,0,'OPEN')
                                """, ids.nextId(), scheduleId, n);
                    }
                }
            }
        }
        return R.ok(Map.of("createdSchedules", created));
    }

    @PutMapping("/quota/{slotId}")
    public R adjustQuota(@PathVariable Long slotId, @RequestBody Map<String, Object> body) {
        int total = Integer.parseInt(String.valueOf(body.get("quotaTotal")));
        Integer occupied = jdbc.queryForObject(
                "SELECT quota_total-remain FROM slot_quota WHERE id=?", Integer.class, slotId);
        int used = occupied == null ? 0 : occupied;
        if (total < used) throw new IllegalArgumentException("新号源总数不能小于已占用数 " + used);
        jdbc.update("""
                UPDATE slot_quota
                SET quota_total=?, remain=?, version=version+1
                WHERE id=?
                """, total, total - used, slotId);
        return R.ok();
    }

    @GetMapping("/config")
    public R configs() {
        return R.ok(jdbc.queryForList("SELECT id,config_key,config_value,remark,update_time FROM sys_config ORDER BY id"));
    }

    @PutMapping("/config/{key}")
    public R updateConfig(@PathVariable String key, @RequestBody Map<String, Object> body) {
        jdbc.update("UPDATE sys_config SET config_value=? WHERE config_key=?",
                String.valueOf(body.get("value")), key);
        return R.ok();
    }

    @GetMapping("/audits")
    public R audits() {
        return R.ok(jdbc.queryForList("""
                SELECT id,operator_id,operator_name,module,operation,biz_no,
                       request_uri,request_param,ip,result_status,cost_time,create_time
                FROM audit_log ORDER BY create_time DESC LIMIT 200
                """));
    }

    @GetMapping("/suspends")
    public R suspends() {
        return R.ok(jdbc.queryForList("""
                SELECT r.id,r.schedule_id,r.doctor_id,r.reason,r.affected_count,
                       r.status,r.audit_remark,r.audit_time,r.create_time,
                       dep.name AS department_name,doc.name AS doctor_name
                FROM suspend_request r
                JOIN doctor_schedule s ON s.id=r.schedule_id
                JOIN department dep ON dep.id=s.department_id
                JOIN doctor doc ON doc.id=r.doctor_id
                ORDER BY r.create_time DESC
                """));
    }

    @PutMapping("/suspends/{id}/audit")
    public R auditSuspend(@PathVariable Long id, @RequestBody Map<String, Object> body) {
        String result = String.valueOf(body.getOrDefault("status", "APPROVED"));
        jdbc.update("UPDATE suspend_request SET status=?,audit_remark=? WHERE id=?",
                result, String.valueOf(body.getOrDefault("remark", "")), id);
        return R.ok();
    }
}
