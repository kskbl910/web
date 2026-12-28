package com.hbut.hospital.appointment;

import com.hbut.hospital.common.CurrentUser;
import com.hbut.hospital.common.R;
import com.hbut.hospital.common.RequireRole;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/appointments")
public class AppointmentController {

    private final AppointmentService service;
    private final JdbcTemplate jdbc;

    public AppointmentController(AppointmentService service, JdbcTemplate jdbc) {
        this.service = service;
        this.jdbc = jdbc;
    }

    @PostMapping
    @RequireRole(1)
    public R book(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                  @RequestHeader(value = "Idempotency-Key", required = false) String idemKey,
                  @RequestBody Map<String, Object> body) {
        Long patientId = resolvePatientId(user, body.get("patientId"));
        Long slotId = Long.valueOf(String.valueOf(body.get("slotId")));
        String condition = body.get("condition") == null ? "" : String.valueOf(body.get("condition"));
        return R.ok(service.book(patientId, slotId, condition, idemKey));
    }

    @GetMapping("/mine")
    @RequireRole({1, 3})
    public R mine(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                  @RequestParam(required = false) Long patientId,
                  @RequestParam(required = false) String status) {
        return R.ok(service.mine(resolvePatientId(user, patientId), status));
    }

    @GetMapping("/{no}")
    @RequireRole({1, 2, 3})
    public R detail(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                   @PathVariable String no,
                   @RequestParam(required = false) Long patientId) {
        if (user.isAdmin()) return R.ok(jdbc.queryForMap("SELECT * FROM appointment WHERE appointment_no=?", no));
        return R.ok(service.detail(resolvePatientId(user, patientId), no));
    }

    @PutMapping("/{no}/cancel")
    @RequireRole(1)
    public R cancel(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                    @PathVariable String no,
                    @RequestBody(required = false) Map<String, Object> body) {
        Long patientId = resolvePatientId(user, body == null ? null : body.get("patientId"));
        String reason = body == null ? "患者取消" : String.valueOf(body.getOrDefault("reason", "患者取消"));
        service.cancel(patientId, no, reason);
        return R.ok();
    }

    @PutMapping("/{no}/reschedule")
    @RequireRole(1)
    public R reschedule(@RequestAttribute(CurrentUser.ATTR) CurrentUser user,
                        @PathVariable String no,
                        @RequestBody Map<String, Object> body) {
        Long patientId = resolvePatientId(user, body.get("patientId"));
        Long newSlotId = Long.valueOf(String.valueOf(body.get("newSlotId")));
        return R.ok(service.reschedule(patientId, no, newSlotId));
    }

    @PostMapping("/{no}/check-in")
    @RequireRole({1, 2})
    public R checkIn(@PathVariable String no) {
        service.changeStatus(no, "CHECK_IN");
        return R.ok();
    }

    @PostMapping("/{no}/call")
    @RequireRole(2)
    public R call(@PathVariable String no) {
        service.changeStatus(no, "CALL");
        return R.ok();
    }

    @PostMapping("/{no}/complete")
    @RequireRole(2)
    public R complete(@PathVariable String no) {
        service.changeStatus(no, "COMPLETE");
        return R.ok();
    }

    @PostMapping("/{no}/no-show")
    @RequireRole(2)
    public R noShow(@PathVariable String no) {
        service.changeStatus(no, "NO_SHOW");
        return R.ok();
    }

    private Long resolvePatientId(CurrentUser user, Object requested) {
        if (requested != null && !String.valueOf(requested).isBlank()) {
            long pid = Long.parseLong(String.valueOf(requested));
            if (user.isPatient()) {
                Long count = jdbc.queryForObject(
                        "SELECT COUNT(*) FROM patient WHERE id=? AND account_user_id=?",
                        Long.class, pid, user.userId());
                if (count == null || count == 0) throw new IllegalArgumentException("就诊人不属于当前账号");
            }
            return pid;
        }
        return jdbc.queryForObject(
                "SELECT id FROM patient WHERE account_user_id=? ORDER BY is_self DESC,id LIMIT 1",
                Long.class, user.userId());
    }
}
