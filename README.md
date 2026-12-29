# 云医约 · 前端（hospital-frontend）

云原生医院门诊预约挂号系统的 Web 前端，包含**患者端、医师端、管理端**三个角色界面。

## 技术栈

- Vue 3（Composition API + `<script setup>`）
- Vite 5
- Vue Router 4（路由登录与角色守卫）
- Element Plus（表单、表格、弹窗、消息提示）
- ECharts 5（管理端运营看板）
- Axios（统一请求封装、Token 注入、401 处理、幂等键）

## 环境要求

- Node.js 18 及以上（建议 20 LTS）
- 后端服务默认运行在 `http://localhost:8081`

## 本地启动

```bash
npm install
npm run dev
```

启动后访问终端输出的地址，默认 `http://localhost:5173`。

开发服务器已在 `vite.config.js` 中把 `/api` 代理到 `http://localhost:8081`，因此**无需处理跨域**；如需指向其他后端地址，修改 `vite.config.js` 中的 `server.proxy['/api'].target`。

## 生产构建

```bash
npm run build
```

产物输出到 `dist/`，可由 Nginx 托管；容器部署使用仓库内的 `Dockerfile` 与 `nginx-docker.conf`。

## 演示账号

| 角色 | 用户名 | 密码 | 登录后路由 |
| --- | --- | --- | --- |
| 患者 | `patient` | `123456` | `/patient` |
| 医师 | `doctor` | `123456` | `/doctor` |
| 管理员 | `admin` | `123456` | `/admin` |

## 目录结构

```
src/
├── api.js                  # Axios 实例、Token、401 跳转、幂等键与 UUID 兼容
├── main.js                 # 应用入口，注册 Element Plus
├── App.vue                 # 根组件
├── styles.css              # 全局样式
├── router/index.js         # 路由表与登录/角色守卫
└── views/
    ├── Login.vue           # 登录与患者注册
    ├── PatientHome.vue     # 患者端：预约挂号、我的预约、就诊人、消息
    ├── DoctorHome.vue      # 医师端：接诊队列、就诊记录与病历详情
    └── AdminHome.vue       # 管理端：运营看板、预约/排班/科室/用户与参数
```

## 局域网多人访问

`vite.config.js` 已配置 `host: 0.0.0.0`，同一局域网内其他电脑可通过
`http://本机IPv4:5173` 访问。注意：非 localhost 的 HTTP 地址不属于浏览器安全上下文，
`src/api.js` 已对 `crypto.randomUUID` 做降级处理，预约类请求可正常生成幂等键。

## 说明

- 登录信息保存在浏览器 `localStorage` 的 `yyy_user` 中。
- 本仓库只包含前端工程；数据库脚本见 `hospital-database`，后端工程见 `hospital-backend`。
