# 云医约系统联调测试报告

测试日期：2026-12-28  
测试环境：Windows 本机、JDK 21、Maven 3.10.2、Node 22、MySQL 26.7、Redis 5.0.14、Spring Boot 3.2.5、Vite 5.4.21  
测试地址：后端 `http://localhost:8081`，前端 `http://localhost:5173`，局域网地址 `http://10.100.119.202:5173`

## 1. 单元测试

执行命令：

```powershell
mvn test
```

结果：通过。

- `AesUtilTest`：2 个用例通过，覆盖病情描述 AES 加解密。
- `JwtUtilTest`：1 个用例通过，覆盖 JWT 生成、解析和非法令牌校验。

## 2. 三端接口冒烟测试

演示账号：`admin / doctor / patient`，密码均为 `123456`。

| 模块 | 接口/流程 | 结果 |
| --- | --- | --- |
| 认证 | 患者、医师、管理员登录 | 通过，返回 JWT 与角色信息 |
| 基础数据 | 科室、医师、排班、号源、字典 | 通过 |
| 就诊人 | 就诊人列表、新增就诊人字段映射 | 通过；已修复 `patient.phone` 缺失问题 |
| 患者预约 | 创建预约、我的预约、取消、号源回池 | 通过 |
| 状态机 | 预约 → 签到 → 叫号 → 病历完成 | 通过，最终状态为 `VISITED` |
| 病历 | 医师提交诊断、医嘱、处方并查询 | 通过，中文内容可正确落库和回显 |
| 消息 | 消息列表、全部已读 | 通过 |
| 医师端 | 按状态查询预约队列 | 通过 |
| 管理端 | 运营统计、预约管理、用户列表、系统参数、审计、停诊审核查询 | 通过 |
| 管理端页面 | ECharts 趋势图、状态图、科室图和参数表格 | 浏览器走查通过 |
| 患者端页面 | 登录、排班列表、我的预约、状态标签 | 浏览器走查通过 |

### 已修复的联调问题

1. 种子 BCrypt 哈希与 `123456` 不匹配，已重新生成哈希并同步到 `sql/02_seed.sql`、`qa/sql/load_test_users.sql` 和运行库。
2. `sys_config` 缺少前端需要的 `remark` 字段，已补充字段、种子说明和运行库结构。
3. `patient` 缺少前端需要的 `phone` 字段，已补充字段、注册/新增就诊人写入逻辑和种子手机号。
4. 同一就诊人重复预约同一号源时，原异常提示被统一包装成“同日限约”；现已区分重复号源唯一约束和同日活动预约唯一约束。

## 3. 20 并发抢同一号源测试

测试数据：`loaduser0001` 至 `loaduser0020`，每个账号对应独立就诊人。  
目标号源：`slot_quota.id = 1100201`，初始余号 1。  
并发方式：20 个请求同时调用 `POST /api/appointments`。

实测结果：

```text
总耗时：966 ms
code=0：1 个
code=30001：19 个，号源已满，请选择其他时段
```

数据库核验：

```text
slot_quota.remain = 0
slot_quota.version = 1
appointment：CREATED 1 条
slot_occupancy：OCCUPIED 1 条
```

结论：Redis Lua 原子预扣、MySQL 乐观锁和 `slot_occupancy` 同事务写入保持一致，未出现超卖、重复占用或余号为负。

## 4. 尚未在本机执行的测试

以下脚本已随工程提供，但本机未安装对应运行器，需在安装 k6/Newman 或使用 Docker 后执行：

- `qa/newman/postman_collection.json`：Newman 接口集合。
- `qa/k6/booking-concurrency.js`：200 并发抢号脚本。
- `qa/k6/query-load.js`：查询混合负载脚本。
- `qa/sql/verify_concurrency.sql`：并发后数据一致性核验 SQL。

## 5. 复现方式

1. 初始化数据库：执行 `sql/01_schema.sql` 和 `sql/02_seed.sql`。
2. 启动 Redis：默认 `localhost:6379`。
3. 启动后端：设置 `MYSQL_PASSWORD` 后执行 `mvn spring-boot:run`。
4. 启动前端：`npm install` 后执行 `npm run dev`。
5. 使用三个演示账号登录并按患者、医师、管理员顺序走查。
