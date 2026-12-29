# 云医约 · 后端（hospital-backend）

云原生医院门诊预约挂号系统的后端服务，提供患者、医师、管理员三端 REST API。

## 技术栈

- Java 17 编译目标（本机可使用 JDK 17/21）
- Spring Boot 3.2.x、Spring Web、Spring JDBC
- MyBatis-Plus（已引入，当前以 JdbcTemplate 为主）
- MySQL 8、HikariCP 连接池
- Redis（号源库存原子扣减、JWT 注销黑名单）
- JJWT（登录令牌）、BCrypt（密码哈希）、AES（病情敏感字段加密）
- Maven、JUnit 5

## 环境要求

- JDK 17 及以上
- Maven 3.8+
- MySQL 8（先初始化 `hospital-database` 仓库中的脚本）
- Redis（默认 `localhost:6379`）

## 配置（环境变量）

配置文件为 `src/main/resources/application.yml`，所有环境相关值均可用环境变量覆盖：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `SERVER_PORT` | `8081` | 服务端口 |
| `MYSQL_HOST` / `MYSQL_PORT` | `localhost` / `3306` | MySQL 地址 |
| `MYSQL_USER` / `MYSQL_PASSWORD` | `root` / `root123` | 数据库账号密码 |
| `MYSQL_DATABASE` | `hospital` | 数据库名（在 JDBC URL 中） |
| `REDIS_HOST` / `REDIS_PORT` | `localhost` / `6379` | Redis 地址 |
| `JWT_SECRET` | 内置课程演示密钥 | 生产环境请覆盖 |
| `APP_AES_KEY` | 内置课程演示密钥 | 病情密文字段密钥，请妥善保管 |

Windows PowerShell 启动示例：

```powershell
$env:MYSQL_PASSWORD="你的MySQL密码"
mvn spring-boot:run
```

## 构建与测试

```bash
mvn clean package
mvn test
```

服务启动后接口前缀为 `http://localhost:8081/api`，健康检查：`GET /actuator/health`。

## 分层结构

```
com.hbut.hospital
├── HospitalApplication.java
├── common/        # 统一响应 R、业务异常、全局异常处理、JWT、鉴权拦截器、
│                  # 当前用户、雪花ID、AES、Web配置、Long精度序列化
├── auth/          # 登录、患者注册、当前用户、登出
├── patient/       # 就诊人管理
├── schedule/      # 科室、医师、排班、号源、字典查询
├── appointment/   # 预约/取消/改约/签到/叫号/完成/爽约与并发扣号事务
├── doctor/        # 医师接诊队列、病历写入与就诊记录查询
├── notification/  # 站内消息
├── stats/         # 管理端运营统计
└── admin/         # 用户、医师建档、科室、排班号源、参数、审计、停诊审核
```

## 核心业务约定

- 统一响应：`{ "code": 0, "message": "success", "data": ... }`，`code=0` 为成功。
- 角色：`1` 患者、`2` 医师、`3` 管理员；通过 `@RequireRole` 与拦截器鉴权。
- 预约状态机：`CREATED → CHECKED_IN → IN_PROGRESS → VISITED`，异常分支 `CANCELLED`、`NO_SHOW`。
- 并发控制：Redis + Lua 预扣库存，数据库 `UPDATE ... WHERE remain>0` 乐观兜底；
  `slot_occupancy` 记录占用流水。
- 唯一性：`uk_apt_patient_slot` 防止同一就诊人重复占同一号源；
  存储生成列 `active_day_key` + `uk_apt_active_day` 实现同科室同日仅一条有效预约，
  取消/爽约后生成列为 NULL，允许再次预约。
- 幂等：预约请求通过 `Idempotency-Key` 与 `uk_apt_idem` 防止重复下单。
- 敏感数据：病情简述使用 AES 加密存储（`condition_cipher`），证件号仅存后四位。
- 雪花 ID：超出 JS 安全整数的 Long 会被序列化为字符串，避免前端精度丢失。

## 容器部署

仓库内提供 `Dockerfile`；完整的 MySQL、Redis、双后端实例与 Nginx 编排位于整体工程的
`deploy/docker-compose.yml`（本后端仓库可单独构建镜像）。

## 说明

数据库建表与演示数据见 `hospital-database` 仓库；前端见 `hospital-frontend` 仓库。
