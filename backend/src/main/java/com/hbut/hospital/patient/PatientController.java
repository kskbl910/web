package com.hbut.hospital.patient;

import com.hbut.hospital.common.CurrentUser;
import com.hbut.hospital.common.IdWorker;
import com.hbut.hospital.common.R;
import com.hbut.hospital.common.RequireRole;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/patients")
@RequireRole(1)
public class PatientController {

    private final JdbcTemplate jdbc;
    private final IdWorker ids;

    public PatientController(JdbcTemplate jdbc, IdWorker ids) {
        this.jdbc = jdbc;
        this.ids = ids;
    }

    @GetMapping
    public R list(@RequestAttribute(CurrentUser.ATTR) CurrentUser user) {
        return R.ok(jdbc.queryForList("""
                SELECT id,name,gender,birth_date,phone,relation,is_self,no_show_count,restrict_until
                FROM patient WHERE account_user_id=? ORDER BY is_self DESC,id
                """, user.userId()));
    }

    @PostMapping
    public R add(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                 @RequestBody Map<String, Object> body) {
        long id = ids.nextId();
        String relation = String.valueOf(body.getOrDefault("relation", "FAMILY"));
        int isSelf = "本人".equals(relation) || "SELF".equalsIgnoreCase(relation) ? 1 : 0;
        jdbc.update("""
                INSERT INTO patient
                (id,account_user_id,patient_no,name,gender,birth_date,phone,relation,is_self,id_card_last4)
                VALUES(?,?,?,?,?,?,?,?,?,?)
                """, id, user.userId(), "P" + id,
                String.valueOf(body.getOrDefault("name", "就诊人")),
                Integer.valueOf(String.valueOf(body.getOrDefault("gender", 1))),
                body.get("birthDate"), body.get("phone"),
                relation, isSelf,
                String.valueOf(body.getOrDefault("idCardLast4", "")));
        return R.ok(Map.of("patientId", id));
    }
}
