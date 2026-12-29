-- “云医约”门诊预约挂号系统数据库结构
-- MySQL 8.0 / InnoDB / utf8mb4
-- 与《设计规格说明书》表3-10～表3-23一致，共 14 张表。

CREATE DATABASE IF NOT EXISTS hospital DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE hospital;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS suspend_request;
DROP TABLE IF EXISTS dict_item;
DROP TABLE IF EXISTS sys_config;
DROP TABLE IF EXISTS notification;
DROP TABLE IF EXISTS visit_record;
DROP TABLE IF EXISTS slot_occupancy;
DROP TABLE IF EXISTS appointment;
DROP TABLE IF EXISTS slot_quota;
DROP TABLE IF EXISTS doctor_schedule;
DROP TABLE IF EXISTS doctor;
DROP TABLE IF EXISTS department;
DROP TABLE IF EXISTS patient;
DROP TABLE IF EXISTS sys_user;

-- 1. 系统用户
CREATE TABLE sys_user (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键，雪花ID',
  username VARCHAR(32) NOT NULL COMMENT '登录名',
  password VARCHAR(100) NOT NULL COMMENT 'BCrypt密码哈希',
  real_name VARCHAR(32) NOT NULL COMMENT '真实姓名',
  phone VARCHAR(20) NULL COMMENT '手机号',
  role TINYINT NOT NULL COMMENT '角色：1患者 2医师 3管理员',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '状态：0禁用 1正常',
  last_login_time DATETIME NULL COMMENT '最近登录时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_username (username),
  UNIQUE KEY uk_sys_user_phone (phone)
) ENGINE=InnoDB COMMENT='系统用户表';

-- 2. 就诊人
CREATE TABLE patient (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  account_user_id BIGINT UNSIGNED NOT NULL COMMENT '所属账号ID',
  patient_no VARCHAR(20) NOT NULL COMMENT '就诊卡号/业务编号',
  name VARCHAR(32) NOT NULL COMMENT '就诊人姓名',
  gender TINYINT NOT NULL DEFAULT 1 COMMENT '性别：1男 2女',
  birth_date DATE NULL COMMENT '出生日期',
  phone VARCHAR(20) NULL COMMENT '就诊人联系手机号',
  id_card_cipher VARCHAR(255) NULL COMMENT '证件号密文；课程演示可仅存后四位',
  id_card_last4 VARCHAR(4) NULL COMMENT '身份证后四位',
  is_self TINYINT NOT NULL DEFAULT 1 COMMENT '是否本人：1是 0家属',
  relation VARCHAR(16) NULL COMMENT '与账号持有人关系',
  no_show_count INT NOT NULL DEFAULT 0 COMMENT '30天内爽约次数',
  restrict_until DATETIME NULL COMMENT '预约限制截止时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_patient_no (patient_no),
  KEY idx_patient_account (account_user_id),
  KEY idx_patient_restrict (restrict_until)
) ENGINE=InnoDB COMMENT='就诊人信息表';

-- 3. 科室
CREATE TABLE department (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  code VARCHAR(20) NOT NULL COMMENT '科室编码',
  name VARCHAR(50) NOT NULL COMMENT '科室名称',
  category VARCHAR(32) NULL COMMENT '科室分类',
  location VARCHAR(100) NULL COMMENT '就诊位置',
  intro VARCHAR(500) NULL COMMENT '科室简介',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '0停用 1正常',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_department_code (code)
) ENGINE=InnoDB COMMENT='科室表';

-- 4. 医师
CREATE TABLE doctor (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '关联用户ID',
  doctor_no VARCHAR(20) NOT NULL COMMENT '医师工号',
  name VARCHAR(32) NOT NULL COMMENT '姓名',
  gender TINYINT NOT NULL DEFAULT 1 COMMENT '性别',
  title VARCHAR(20) NOT NULL COMMENT '职称',
  department_id BIGINT UNSIGNED NOT NULL COMMENT '科室ID',
  specialty VARCHAR(200) NULL COMMENT '擅长方向',
  introduction TEXT NULL COMMENT '简介',
  avatar_url VARCHAR(255) NULL COMMENT '头像',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '0停诊/不可约 1正常',
  is_deleted TINYINT NOT NULL DEFAULT 0,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_doctor_user (user_id),
  UNIQUE KEY uk_doctor_no (doctor_no),
  KEY idx_doctor_department (department_id)
) ENGINE=InnoDB COMMENT='医师信息表';

-- 5. 排班
CREATE TABLE doctor_schedule (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  doctor_id BIGINT UNSIGNED NOT NULL COMMENT '医师ID',
  department_id BIGINT UNSIGNED NOT NULL COMMENT '科室ID',
  work_date DATE NOT NULL COMMENT '出诊日期',
  period TINYINT NOT NULL COMMENT '时段：1上午 2下午',
  start_time TIME NOT NULL DEFAULT '08:00:00',
  end_time TIME NOT NULL DEFAULT '12:00:00',
  slot_count INT NOT NULL DEFAULT 0 COMMENT '号源行数',
  version INT NOT NULL DEFAULT 0 COMMENT '版本号',
  status VARCHAR(16) NOT NULL DEFAULT 'OPEN' COMMENT 'OPEN/FULL/SUSPENDED/CLOSED',
  publish_time DATETIME NULL COMMENT '发布时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_schedule_doctor_date_period (doctor_id, work_date, period),
  KEY idx_schedule_dept_date (department_id, work_date)
) ENGINE=InnoDB COMMENT='医师排班表';

-- 6. 号源
CREATE TABLE slot_quota (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  schedule_id BIGINT UNSIGNED NOT NULL COMMENT '排班ID',
  slot_no INT NOT NULL COMMENT '号序',
  quota_total INT NOT NULL DEFAULT 1 COMMENT '该号位可约数',
  remain INT NOT NULL DEFAULT 1 COMMENT '剩余数',
  version INT NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
  status VARCHAR(16) NOT NULL DEFAULT 'OPEN' COMMENT 'OPEN/FULL/CLOSED',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_slot_schedule_no (schedule_id, slot_no),
  KEY idx_slot_schedule_status (schedule_id, status)
) ENGINE=InnoDB COMMENT='号源余量表';

-- 7. 占用流水
CREATE TABLE slot_occupancy (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  schedule_id BIGINT UNSIGNED NOT NULL COMMENT '排班ID',
  slot_id BIGINT UNSIGNED NOT NULL COMMENT '号源ID',
  appointment_id BIGINT UNSIGNED NOT NULL COMMENT '预约单ID',
  patient_id BIGINT UNSIGNED NOT NULL COMMENT '就诊人ID',
  occupy_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '占用时间',
  release_time DATETIME NULL COMMENT '释放时间',
  status VARCHAR(16) NOT NULL DEFAULT 'OCCUPIED' COMMENT 'OCCUPIED/RELEASED',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_occ_schedule (schedule_id),
  KEY idx_occ_slot (slot_id),
  KEY idx_occ_appointment (appointment_id)
) ENGINE=InnoDB COMMENT='号源占用记录表';

-- 8. 预约单
CREATE TABLE appointment (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  appointment_no VARCHAR(24) NOT NULL COMMENT '预约单号',
  patient_id BIGINT UNSIGNED NOT NULL COMMENT '就诊人ID',
  slot_id BIGINT UNSIGNED NOT NULL COMMENT '号源ID',
  schedule_id BIGINT UNSIGNED NOT NULL COMMENT '排班ID',
  doctor_id BIGINT UNSIGNED NOT NULL COMMENT '医师ID',
  department_id BIGINT UNSIGNED NOT NULL COMMENT '科室ID',
  work_date DATE NOT NULL COMMENT '就诊日期',
  period TINYINT NOT NULL COMMENT '时段',
  slot_no INT NOT NULL COMMENT '号序',
  fee DECIMAL(6,2) NOT NULL DEFAULT 0.00 COMMENT '挂号费，本期无支付仅快照',
  status VARCHAR(16) NOT NULL DEFAULT 'CREATED' COMMENT 'CREATED/CHECKED_IN/IN_PROGRESS/VISITED/CANCELLED/NO_SHOW',
  idempotency_key VARCHAR(64) NULL COMMENT '幂等键',
  condition_cipher VARCHAR(1024) NULL COMMENT '病情简述AES密文',
  active_day_key VARCHAR(64) GENERATED ALWAYS AS (
    CASE WHEN status IN ('CANCELLED','NO_SHOW') THEN NULL
         ELSE CONCAT(patient_id, '-', department_id, '-', work_date) END
  ) STORED COMMENT '同就诊人同科室同日活动单唯一键',
  source TINYINT NOT NULL DEFAULT 1 COMMENT '1线上 2窗口',
  book_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '预约时间',
  check_in_time DATETIME NULL,
  call_time DATETIME NULL,
  visit_time DATETIME NULL,
  cancel_reason VARCHAR(100) NULL,
  reschedule_from VARCHAR(24) NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_appointment_no (appointment_no),
  UNIQUE KEY uk_apt_idem (idempotency_key),
  UNIQUE KEY uk_apt_patient_slot (patient_id, slot_id),
  UNIQUE KEY uk_apt_active_day (active_day_key),
  KEY idx_apt_schedule_status (schedule_id, status),
  KEY idx_apt_patient_status (patient_id, status, create_time),
  KEY idx_apt_doctor_date (doctor_id, work_date)
) ENGINE=InnoDB COMMENT='预约挂号单表';

-- 9. 就诊记录
CREATE TABLE visit_record (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  appointment_id BIGINT UNSIGNED NOT NULL COMMENT '预约单ID',
  patient_id BIGINT UNSIGNED NOT NULL COMMENT '患者ID',
  doctor_id BIGINT UNSIGNED NOT NULL COMMENT '医师ID',
  chief_complaint VARCHAR(500) NULL COMMENT '主诉',
  diagnosis VARCHAR(1000) NULL COMMENT '诊断',
  advice VARCHAR(1000) NULL COMMENT '医嘱',
  prescription VARCHAR(1000) NULL COMMENT '处方/处置建议',
  visit_time DATETIME NULL COMMENT '就诊完成时间',
  status VARCHAR(16) NOT NULL DEFAULT 'SUBMITTED',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_visit_appointment (appointment_id)
) ENGINE=InnoDB COMMENT='就诊记录表';

-- 10. 通知
CREATE TABLE notification (
  id BIGINT UNSIGNED NOT NULL COMMENT '主键',
  receiver_id BIGINT UNSIGNED NOT NULL COMMENT '接收用户ID',
  receiver_role TINYINT NULL COMMENT '接收角色',
  title VARCHAR(100) NOT NULL COMMENT '标题',
  content VARCHAR(500) NOT NULL COMMENT '内容',
  type TINYINT NOT NULL COMMENT '1成功 2取消改约 3停诊 4提醒 5公告',
  biz_id BIGINT NULL COMMENT '业务ID',
  read_flag TINYINT NOT NULL DEFAULT 0 COMMENT '0未读 1已读',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_notification_receiver_read (receiver_id, read_flag, create_time)
) ENGINE=InnoDB COMMENT='消息通知表';

-- 11. 参数
CREATE TABLE sys_config (
  id BIGINT UNSIGNED NOT NULL,
  config_key VARCHAR(64) NOT NULL COMMENT '参数键',
  config_value VARCHAR(255) NOT NULL COMMENT '参数值',
  value_type VARCHAR(16) NOT NULL DEFAULT 'STRING',
  group_code VARCHAR(32) NOT NULL DEFAULT 'common' COMMENT '参数分组',
  remark VARCHAR(255) NULL COMMENT '参数说明',
  version INT NOT NULL DEFAULT 0,
  update_by BIGINT UNSIGNED NULL,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_config_key (config_key)
) ENGINE=InnoDB COMMENT='系统参数表';

-- 12. 字典
CREATE TABLE dict_item (
  id BIGINT UNSIGNED NOT NULL,
  dict_type VARCHAR(32) NOT NULL COMMENT '字典类型',
  dict_code VARCHAR(32) NOT NULL COMMENT '字典编码',
  dict_label VARCHAR(64) NOT NULL COMMENT '显示名称',
  sort_no INT NOT NULL DEFAULT 100,
  enabled TINYINT NOT NULL DEFAULT 1,
  remark VARCHAR(200) NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_dict_type_code (dict_type, dict_code),
  KEY idx_dict_type_sort (dict_type, enabled, sort_no)
) ENGINE=InnoDB COMMENT='数据字典表';

-- 13. 停诊申请
CREATE TABLE suspend_request (
  id BIGINT UNSIGNED NOT NULL,
  schedule_id BIGINT UNSIGNED NOT NULL,
  doctor_id BIGINT UNSIGNED NOT NULL,
  reason VARCHAR(300) NOT NULL,
  affected_count INT NOT NULL DEFAULT 0,
  status VARCHAR(16) NOT NULL DEFAULT 'PENDING' COMMENT 'PENDING/APPROVED/REJECTED',
  audit_by BIGINT UNSIGNED NULL,
  audit_remark VARCHAR(300) NULL,
  audit_time DATETIME NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_suspend_schedule (schedule_id),
  KEY idx_suspend_doctor_status (doctor_id, status)
) ENGINE=InnoDB COMMENT='停诊申请表';

-- 14. 审计日志（不建物理外键，保证写入性能）
CREATE TABLE audit_log (
  id BIGINT UNSIGNED NOT NULL,
  operator_id BIGINT UNSIGNED NULL,
  operator_name VARCHAR(32) NULL,
  role TINYINT NULL,
  module VARCHAR(32) NOT NULL,
  operation VARCHAR(64) NOT NULL,
  biz_no VARCHAR(64) NULL,
  request_uri VARCHAR(200) NULL,
  request_param TEXT NULL,
  ip VARCHAR(45) NULL,
  result_status TINYINT NOT NULL DEFAULT 1,
  error_msg VARCHAR(500) NULL,
  cost_time INT NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_audit_op_create (operator_id, create_time),
  KEY idx_audit_module_create (module, create_time)
) ENGINE=InnoDB COMMENT='审计日志表';

SET FOREIGN_KEY_CHECKS = 1;
