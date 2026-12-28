# 云医约 · 云原生医院门诊预约挂号系统

《软件系统开发实践》选题 4 的可运行实现。系统按四天集中实践口径开发，覆盖患者预约、医师接诊、管理员运营三类角色，支持 MySQL 持久化、Redis/Lua 并发扣号、JWT/RBAC、预约状态机、加密病情、站内通知、运营图表和容器化部署。

## 1. 技术栈

- 前端：Vue 3 + Vite + Element Plus + ECharts + Axios + Vue Router
- 后端：Java 17 + Spring Boot 3.2 + Spring JDBC + MyBatis-Plus + JWT + BCrypt
- 数据：MySQL 8.0、Redis 7
- 部署：Nginx 1.24 + 两个后端实例 + Docker Compose
- 测试：JUnit 5、Newman/Postman、k6 并发与性能脚本、SQL 一致性核验

> 本期按项目计划书不包含在线支付、RabbitMQ、Kubernetes 和 Spring Cloud。

## 2. 目录结构

```text
hospital-appointment-cloud/
├── sql/                         # 14 张表结构与演示种子数据
│   ├── 01_schema.sql
│   └── 02_seed.sql
├── backend/                     # A/B：Spring Boot 后端
│   ├── src/main/java/com/hbut/hospital/
│   └── src/main/resources/
├── frontend/                    # C：患者/医师/管理员三端 SPA
│   └── src/views/
├── qa/                          # D：接口、并发、测试数据与核验脚本
│   ├── newman/
│   ├── k6/
│   └── sql/
├── deploy/                      # D：Docker Compose 与环境变量样例
└── docs/                        # 需求、设计、计划书和提取文本
```

## 3. 最快启动：Docker Compose

前置条件：本机安装 Docker Desktop / Docker Engine 与 Compose v2。

```bash
cd hospital-appointment-cloud
cp deploy/.env.example deploy/.env   # Windows PowerShell: Copy-Item deploy/.env.example deploy/.env
docker compose -f deploy/docker-compose.yml up -d --build
```

首次启动会自动执行 `sql/01_schema.sql` 和 `sql/02_seed.sql`。

访问：

- 系统首页：<http://localhost>
- 后端健康检查：<http://localhost/actuator/health>
- Prometheus 指标：<http://localhost/actuator/prometheus>

演示账号密码均为 `123456`：

| 角色 | 用户名 | 说明 |
|---|---|---|
| 管理员 | `admin` | 运营看板、预约管理、排班号源、科室、用户和参数 |
| 医师 | `doctor` | 当日队列、签到/叫号/完成/爽约、就诊记录 |
| 患者 | `patient` | 查科室/排班/号源、预约、取消、改约、就诊人、消息 |

局域网多人访问时，将 `localhost` 替换为本机 IPv4 地址，并放行 Windows 防火墙的 80 端口。外网多人访问需要云服务器、公网 IP 或内网穿透；当前 Compose 已监听 `0.0.0.0:80`，但未提供公网域名和 HTTPS 证书。

## 4. 本地开发启动

### 4.1 数据库与 Redis

```bash
docker run -d --name yyy-mysql -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=root123 -e MYSQL_DATABASE=hospital \
  -v "$PWD/sql:/docker-entrypoint-initdb.d:ro" mysql:8.0

docker run -d --name yyy-redis -p 6379:6379 redis:7-alpine
```

### 4.2 后端

需要 JDK 17、Maven 3.9+。

```bash
cd backend
mvn spring-boot:run
```

默认端口 `8081`，可用环境变量 `MYSQL_HOST`、`MYSQL_PASSWORD`、`REDIS_HOST`、`SERVER_PORT` 覆盖。

### 4.3 前端

需要 Node.js 18+（推荐 22）。

```bash
cd frontend
npm install
npm run dev
```

访问 <http://localhost:5173>，Vite 会把 `/api` 代理到 `http://localhost:8081`。

## 5. 核心业务规则

1. Redis Lua 原子预扣号源，Redis 异常或键缺失时回源 MySQL 重建。
2. MySQL 使用 `version` 乐观锁执行 `remain=remain-1`，防止数据库层超卖。
3. `uk_apt_patient_slot(patient_id, slot_id)` 防止同一就诊人重复占同一号源。
4. `active_day_key` 生成列与 `uk_apt_active_day` 实现“同一就诊人、同一科室、同一天仅一个活动预约”，取消或爽约后生成列为 NULL，可再次预约。
5. 预约状态机：`CREATED → CHECKED_IN → IN_PROGRESS → VISITED`，异常分支为 `CANCELLED`、`NO_SHOW`。
6. 累计 3 次爽约写入 `restrict_until`，暂停预约 7 天。
7. 病情简述使用 AES-256-CBC 加密；身份证只保留后四位。
8. 所有业务接口使用统一响应 `{code,message,data}`，`code=0` 表示成功。

## 6. 测试

本机已完成三端接口冒烟、浏览器走查和 20 并发抢号验证，详见 [`qa/TEST_REPORT.md`](qa/TEST_REPORT.md)。

### 6.1 后端单元测试

```bash
cd backend
mvn test
```

### 6.2 Newman 接口回归

```bash
npm install -g newman
newman run qa/newman/postman_collection.json \
  --env-var baseUrl=http://localhost:8081
```

### 6.3 200 并发抢同一号源

先构造独立患者并扩容目标号源：

```sql
SOURCE qa/sql/load_test_users.sql;
UPDATE slot_quota SET quota_total=200, remain=200 WHERE id=<目标slotId>;
```

运行：

```bash
k6 run -e BASE_URL=http://localhost:8081 -e SLOT_ID=<目标slotId> \
  qa/k6/booking-concurrency.js
```

压测后执行 `qa/sql/verify_concurrency.sql`，替换目标 `slotId`，核验：

- 成功预约数 = 实际占用数 = 号源扣减数，且不超过号源总量；
- 同一患者同一号源无重复；
- 同就诊人同科室同日无重复活动预约；
- 不允许出现负剩余量。

查询类性能脚本：

```bash
k6 run -e PATIENT_TOKEN=<登录token> qa/k6/query-load.js
```

## 7. GitHub 共享

仓库已通过 `.gitignore` 排除 `node_modules/`、`target/`、IDE 配置、日志和密钥。提交：

```bash
git init
git add .
git commit -m "feat: 完成云医约前后端、数据库、测试与部署脚本"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

组员克隆后按第 3 节即可启动。若使用 GitHub Desktop，直接选择本目录并发布仓库即可。

## 8. 文档位置

- 项目开发计划书：`docs/_extracted/plan.txt`
- 需求规格说明书：`docs/02-需求规格说明书/需求规格说明书.docx`
- 设计规格说明书提取文本：`docs/_extracted/design_utf8.txt`
- 角色分工与交付映射：`docs/角色分工与交付映射.md`

## 9. 当前限制

- 局域网访问需放行前端端口（当前 Vite 为 `5173`）或 Docker/Nginx 的 `80` 端口；外网访问仍需云服务器、公网 IP、内网穿透或域名。
- 未提供真实云服务器、域名、HTTPS 证书和公网部署账号；公网发布需补充服务器信息。
- 数据库初始化脚本面向空数据卷；已有 MySQL 库需手动执行 `sql/` 下脚本。
- `uk_apt_patient_slot` 会保留同一就诊人对同一号源的历史唯一记录；取消后可改选其他号序，或由管理员清理历史测试预约后再复用该号序。
- Newman 与 k6 脚本已提供，但完整 200 并发指标需安装对应运行器后执行；当前已用 20 并发真实抢号验证一致性。
