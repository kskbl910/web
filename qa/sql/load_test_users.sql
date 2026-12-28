-- 并发测试用户：loaduser0001 ~ loaduser0500，密码均为 123456
-- 每个账号一个独立就诊人，避免“同一就诊人同一号源/同日同科室唯一约束”干扰抢号测试。
USE hospital;

INSERT INTO sys_user(id,username,password,real_name,phone,role,status)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<500)
SELECT 200000+n,
       CONCAT('loaduser', LPAD(n,4,'0')),
       '$2a$10$yWt7I/zQq0153wBw6Gz1duXiLKK1Il7BWOHY2whUyrnaQDrkOHQW.',
       CONCAT('压测用户',n),
       CONCAT('139', LPAD(20000000+n,8,'0')),
       1,1
FROM seq
ON DUPLICATE KEY UPDATE real_name=VALUES(real_name);

INSERT INTO patient(id,account_user_id,patient_no,name,gender,is_self,relation)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<500)
SELECT 210000+n,200000+n,CONCAT('LOADP',LPAD(n,6,'0')),CONCAT('压测就诊人',n),1,1,'SELF'
FROM seq
ON DUPLICATE KEY UPDATE name=VALUES(name);
