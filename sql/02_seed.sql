USE hospital;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE audit_log;
TRUNCATE suspend_request;
TRUNCATE dict_item;
TRUNCATE sys_config;
TRUNCATE notification;
TRUNCATE visit_record;
TRUNCATE slot_occupancy;
TRUNCATE appointment;
TRUNCATE slot_quota;
TRUNCATE doctor_schedule;
TRUNCATE doctor;
TRUNCATE department;
TRUNCATE patient;
TRUNCATE sys_user;
SET FOREIGN_KEY_CHECKS = 1;

-- 三个演示账号密码均为 123456（BCrypt）
INSERT INTO sys_user(id,username,password,real_name,phone,role,status) VALUES
(1001,'admin','$2a$10$yWt7I/zQq0153wBw6Gz1duXiLKK1Il7BWOHY2whUyrnaQDrkOHQW.','系统管理员','13800000001',3,1),
(1002,'doctor','$2a$10$yWt7I/zQq0153wBw6Gz1duXiLKK1Il7BWOHY2whUyrnaQDrkOHQW.','张医生','13800000002',2,1),
(1003,'patient','$2a$10$yWt7I/zQq0153wBw6Gz1duXiLKK1Il7BWOHY2whUyrnaQDrkOHQW.','李同学','13800000003',1,1);

INSERT INTO department(id,code,name,category,location,intro,status) VALUES
(2001,'NEI','内科','普通门诊','门诊楼2层A区','常见内科疾病诊治',1),
(2002,'WAI','外科','普通门诊','门诊楼2层B区','普外科常见疾病诊治',1),
(2003,'ER','儿科','普通门诊','门诊楼3层C区','儿童常见病诊治',1),
(2004,'TCM','中医科','中医门诊','门诊楼4层D区','中医调理与慢性病管理',1);

INSERT INTO doctor(id,user_id,doctor_no,name,gender,title,department_id,specialty,introduction,status) VALUES
(3001,1002,'D2026001','张医生',1,'主治医师',2001,'呼吸系统疾病、消化系统疾病','从事内科临床工作多年。',1);

INSERT INTO patient(id,account_user_id,patient_no,name,gender,birth_date,phone,id_card_last4,is_self,relation,no_show_count) VALUES
(4001,1003,'P20260001','李同学',1,'2005-10-20','13800000003','1234',1,'本人',0);

-- 未来 3 天，每天上午/下午两个排班
INSERT INTO doctor_schedule(id,doctor_id,department_id,work_date,period,start_time,end_time,slot_count,status,publish_time)
WITH RECURSIVE days(d) AS (
  SELECT 0 UNION ALL SELECT d+1 FROM days WHERE d<2
), periods(p,st,et) AS (
  SELECT 1,'08:00:00','12:00:00' UNION ALL
  SELECT 2,'14:00:00','17:30:00'
)
SELECT 5000 + d*10 + p, 3001, 2001, DATE_ADD(CURDATE(), INTERVAL d DAY), p, st, et, 20, 'OPEN', NOW()
FROM days CROSS JOIN periods;

-- 每个排班 20 个号源
INSERT INTO slot_quota(id,schedule_id,slot_no,quota_total,remain,version,status)
WITH RECURSIVE seq(n) AS (
  SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<20
)
SELECT 600000 + s.id*100 + n, s.id, n, 1, 1, 0, 'OPEN'
FROM doctor_schedule s CROSS JOIN seq;

INSERT INTO sys_config(id,config_key,config_value,value_type,group_code,remark,version) VALUES
(7001,'appointment.open_days','7','NUMBER','appointment','开放未来预约天数',0),
(7002,'appointment.cancel_deadline_hours','2','NUMBER','appointment','就诊前可取消的最短小时数',0),
(7003,'appointment.no_show_limit','3','NUMBER','appointment','统计周期内爽约次数阈值',0),
(7004,'appointment.restrict_days','7','NUMBER','appointment','达到爽约阈值后的限制预约天数',0),
(7005,'appointment.no_show_window_days','30','NUMBER','appointment','爽约统计滚动窗口天数',0);

INSERT INTO dict_item(id,dict_type,dict_code,dict_label,sort_no,enabled) VALUES
(8001,'period','1','上午',1,1),
(8002,'period','2','下午',2,1),
(8003,'appointment_status','CREATED','已预约',1,1),
(8004,'appointment_status','CHECKED_IN','候诊中',2,1),
(8005,'appointment_status','IN_PROGRESS','就诊中',3,1),
(8006,'appointment_status','VISITED','已完成',4,1),
(8007,'appointment_status','CANCELLED','已取消',5,1),
(8008,'appointment_status','NO_SHOW','爽约',6,1),
(8009,'cancel_reason','TIME_CONFLICT','时间冲突',1,1),
(8010,'cancel_reason','PERSONAL','个人原因',2,1),
(8011,'relation','SELF','本人',1,1),
(8012,'relation','FAMILY','家属',2,1);

INSERT INTO notification(id,receiver_id,receiver_role,title,content,type,biz_id,read_flag) VALUES
(9001,1003,1,'欢迎使用云医约','您可以在“号源查询”中选择科室、日期和时段进行预约。',5,NULL,0);
