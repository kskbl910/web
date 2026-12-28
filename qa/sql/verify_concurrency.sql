-- 并发抢号后的数据一致性核验。将 :slotId 替换为实际压测号源。
USE hospital;
SET @slotId = 600000;

SELECT
  q.quota_total,
  q.remain,
  (q.quota_total - q.remain) AS occupied,
  (SELECT COUNT(*) FROM appointment a
    WHERE a.slot_id=q.id AND a.status NOT IN ('CANCELLED','NO_SHOW')) AS active_appointments,
  (SELECT COUNT(*) FROM slot_occupancy o
    WHERE o.slot_id=q.id AND o.status='OCCUPIED') AS occupied_rows
FROM slot_quota q WHERE q.id=@slotId;

-- 期望：remain>=0；occupied=active_appointments=occupied_rows；均不超过 quota_total。
SELECT patient_id, slot_id, COUNT(*) AS duplicate_count
FROM appointment
WHERE slot_id=@slotId AND status NOT IN ('CANCELLED','NO_SHOW')
GROUP BY patient_id, slot_id
HAVING COUNT(*)>1;
-- 期望：0 行（同一患者同一号源无重复）。

SELECT active_day_key, COUNT(*) AS day_count
FROM appointment
WHERE status NOT IN ('CANCELLED','NO_SHOW')
GROUP BY active_day_key
HAVING COUNT(*)>1;
-- 期望：0 行（同就诊人同科室同日无重复活动预约）。
