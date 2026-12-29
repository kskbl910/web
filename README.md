# 云医约 · 数据库（hospital-database）

云原生医院门诊预约挂号系统的 MySQL 数据库脚本，共 **14 张表**，包含建表脚本、演示种子数据和并发测试 SQL。

## 环境要求

- MySQL 8.x
- 字符集 `utf8mb4`

## 初始化步骤

先创建数据库（如尚未创建）：

```sql
CREATE DATABASE IF NOT EXISTS hospital
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;
USE hospital;
```

然后按顺序执行：

1. `01_schema.sql`：建库表、主键、外键、唯一约束、索引、存储生成列。
2. `02_seed.sql`：演示账号、科室、医师、就诊人、排班号源、系统参数与字典。

命令行示例：

```bash
mysql -uroot -p hospital < 01_schema.sql
mysql -uroot -p hospital < 02_seed.sql
```

> `02_seed.sql` 会按脚本中的顺序清空并重建业务表数据，请勿在生产库直接执行。

## 演示账号

三个账号密码均为 `123456`（库中为 BCrypt 哈希）：

| 角色 | 用户名 | 用户 ID | 业务档案 ID |
| --- | --- | --- | --- |
| 管理员 | `admin` | 1001 | — |
| 医师 | `doctor` | 1002 | doctor.id = 3001 |
| 患者 | `patient` | 1003 | patient.id = 4001 |

种子还包含 4 个科室、医师排班与号源、系统参数、字典和欢迎消息。

## 表结构分组

### 用户与权限

- `sys_user`：登录账号，`role` 为 1 患者 / 2 医师 / 3 管理员，含 BCrypt 密码、状态、逻辑删除。
- `patient`：就诊人档案，关联 `sys_user.id`，支持本人与家庭成员，含脱敏证件号、爽约次数与限制期。
- `doctor`：医师档案，关联登录账号、科室、工号、职称、擅长与停诊状态。
- `department`：科室信息（编码、分类、位置、简介）。

### 排班与号源

- `doctor_schedule`：医师出诊排班（日期、上下午、起止时间、状态），`(doctor_id, work_date, period)` 唯一。
- `slot_quota`：号源余量，按“号序”一行一个名额，含 `quota_total`、`remain`、乐观锁 `version`。
- `slot_occupancy`：号源占用/释放流水，关联预约单与就诊人。

### 预约与就诊

- `appointment`：预约挂号单，含单号、号源/排班/医师/科室冗余、状态机、幂等键、AES 病情密文。
- `visit_record`：就诊病历（诊断、医嘱、处方），与预约单一对一。

### 通知、配置与审计

- `notification`：站内消息。
- `sys_config`：可动态调整的预约参数（开放天数、取消时限、爽约阈值等）。
- `dict_item`：数据字典。
- `suspend_request`：医师停诊/替诊申请与审核。
- `audit_log`：关键操作审计日志。

## 关键约束

- `uk_sys_user_username`、`uk_sys_user_phone`：账号、手机号唯一。
- `uk_doctor_user`、`uk_doctor_no`：医师账号与工号唯一。
- `uk_slot_schedule_no`：同一排班下号序唯一。
- `uk_appointment_no`：预约单号唯一。
- `uk_apt_idem`：幂等键唯一。
- `uk_apt_patient_slot(patient_id, slot_id)`：同一就诊人不能重复预约同一号源（历史取消单也占用该唯一键）。
- `active_day_key` 为 STORED 生成列：仅对未取消/未爽约的有效预约生成
  `患者-科室-日期`，配合 `uk_apt_active_day` 实现同科室同日限约；取消或爽约后该列为 NULL，可重新预约。

## 并发测试 SQL（`qa/`）

- `qa/load_test_users.sql`：生成 500 个压测账号及对应就诊人（密码同为 `123456` 的 BCrypt 哈希）。
- `qa/verify_concurrency.sql`：抢号后的一致性核验模板，使用前把目标 `slotId` 替换为实际号源 ID，
  核对 `slot_quota.remain`、`slot_occupancy` 占用数与有效预约数是否一致、有无超卖。

## 说明

- 后端连接配置见 `hospital-backend/src/main/resources/application.yml`，通过 `MYSQL_PASSWORD` 等环境变量注入。
- 字符集统一为 `utf8mb4`，避免中文与表情写入乱码。
