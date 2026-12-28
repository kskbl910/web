package com.hbut.hospital.notification;

import com.hbut.hospital.common.CurrentUser;
import com.hbut.hospital.common.R;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/notifications")
public class NotificationController {

    private final JdbcTemplate jdbc;

    public NotificationController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping
    public R list(@RequestAttribute(CurrentUser.ATTR) CurrentUser user) {
        return R.ok(jdbc.queryForList("""
                SELECT id,title,content,type,read_flag,create_time
                FROM notification WHERE receiver_id=? ORDER BY create_time DESC LIMIT 50
                """, user.userId()));
    }

    @PutMapping("/{id}/read")
    public R read(@RequestAttribute(CurrentUser.ATTR) CurrentUser user, @PathVariable Long id) {
        jdbc.update("UPDATE notification SET read_flag=1 WHERE id=? AND receiver_id=?", id, user.userId());
        return R.ok();
    }

    @PutMapping("/read-all")
    public R readAll(@RequestAttribute(CurrentUser.ATTR) CurrentUser user) {
        jdbc.update("UPDATE notification SET read_flag=1 WHERE receiver_id=?", user.userId());
        return R.ok();
    }
}
