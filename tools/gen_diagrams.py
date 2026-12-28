# -*- coding: utf-8 -*-
"""
《云原生医院门诊预约挂号系统》需求规格说明书配图生成脚本
运行： python tools/gen_diagrams.py
输出： docs/02-需求规格说明书/diagrams/*.png 与 *.svg
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Polygon, Circle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "docs", "02-需求规格说明书", "diagrams"))

INK = "#1f2328"
BLUE = "#2f5597"
FILL = "#eaf1fb"
FILL2 = "#f4f7fa"
WHITE = "#ffffff"
GRAY = "#6e7781"
ORANGE = "#b26a00"


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(0, h)
    ax.axis("off"); ax.set_aspect("equal")
    return fig, ax


def box(ax, cx, cy, w, h, text, fs=9, fc=FILL, ec=BLUE, lw=1.1, rounded=True,
        weight="normal", color=INK, z=2, ls="-"):
    r = min(min(w, h) * 0.2, 0.13) if rounded else 0
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=%.3f" % r,
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=z, linestyle=ls))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=color,
            zorder=z + 1, linespacing=1.45, fontweight=weight)


def rect(ax, x, y, w, h, fc="none", ec=BLUE, lw=1.0, ls="-", z=1, alpha=1.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=lw, linestyle=ls, zorder=z, alpha=alpha))


def arrow(ax, pts, label=None, lx=None, ly=None, fs=7.4, ls="-", color=INK,
          lw=1.05, ha="center", rot=0, head=True, z=1.5, weight="normal"):
    pts = [tuple(p) for p in pts]
    if len(pts) > 2:
        ax.plot([p[0] for p in pts[:-1]], [p[1] for p in pts[:-1]], ls=ls, color=color,
                lw=lw, zorder=z, solid_capstyle="round")
    if head:
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=0, shrinkB=0,
                                    mutation_scale=10, linestyle=ls), zorder=z)
    else:
        ax.plot([pts[-2][0], pts[-1][0]], [pts[-2][1], pts[-1][1]], ls=ls, color=color,
                lw=lw, zorder=z, solid_capstyle="round")
    if label and lx is not None:
        ax.text(lx, ly, label, fontsize=fs, color=color, ha=ha, va="center", rotation=rot,
                zorder=z + 0.5, weight=weight,
                bbox=dict(boxstyle="square,pad=0.14", fc=WHITE, ec="none", alpha=0.88))


def diamond(ax, cx, cy, w, h, text, fs=7.6):
    ax.add_patch(Polygon([[cx, cy + h / 2], [cx + w / 2, cy], [cx, cy - h / 2], [cx - w / 2, cy]],
                         closed=True, facecolor="#fff8e1", edgecolor=ORANGE, lw=1.1, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3, linespacing=1.4)


def ell(ax, cx, cy, w, h, text, fs=7.8, fc=WHITE, ec=BLUE):
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor=fc, edgecolor=ec, lw=1.05, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3, linespacing=1.35)


def actor(ax, cx, cy, label, fs=9):
    hy = cy + 0.62
    ax.add_patch(Circle((cx, hy + 0.16), 0.15, facecolor=WHITE, edgecolor=INK, lw=1.1, zorder=3))
    ax.plot([cx, cx], [cy, hy], color=INK, lw=1.2, zorder=3)
    ax.plot([cx - 0.3, cx + 0.3], [hy - 0.02, hy - 0.02], color=INK, lw=1.2, zorder=3)
    ax.plot([cx, cx - 0.24], [cy, cy - 0.3], color=INK, lw=1.2, zorder=3)
    ax.plot([cx, cx + 0.24], [cy, cy - 0.3], color=INK, lw=1.2, zorder=3)
    ax.text(cx, cy - 0.44, label, ha="center", va="top", fontsize=fs, color=INK, zorder=3)


def state(ax, cx, cy, w, h, text, fs=8.2, fc="#eef4fc"):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.16",
                                linewidth=1.15, edgecolor=BLUE, facecolor=fc, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3, linespacing=1.4)


def classbox(ax, cx, cy, w, title, attrs, ops, h=1.78, fs=6.9, fc=WHITE):
    top = cy + h / 2
    x0 = cx - w / 2
    ax.add_patch(Rectangle((x0, cy - h / 2), w, h, facecolor=fc, edgecolor=BLUE, lw=1.15, zorder=2))
    ax.add_patch(Rectangle((x0, top - 0.34), w, 0.34, facecolor="#dbe6f6", edgecolor=BLUE, lw=1.15, zorder=3))
    ax.text(cx, top - 0.17, title, ha="center", va="center", fontsize=fs + 0.6, weight="bold",
            color=INK, zorder=4)
    y = top - 0.34
    ax.plot([x0, x0 + w], [y, y], color=BLUE, lw=1.0, zorder=3)
    n, m = len(attrs), len(ops)
    content = (n + m) * 0.185 + 0.12
    pad = max(0.06, (h - 0.34 - content) / 2)
    y0 = y - pad
    for i, a in enumerate(attrs):
        ax.text(x0 + 0.1, y0 - 0.09 - i * 0.185, a, ha="left", va="center", fontsize=fs,
                color=INK, zorder=4)
    y2 = y0 - 0.09 - (n - 0.5) * 0.185
    ax.plot([x0, x0 + w], [y2, y2], color=BLUE, lw=1.0, zorder=3)
    for i, o in enumerate(ops):
        ax.text(x0 + 0.1, y2 - 0.09 - i * 0.185, o, ha="left", va="center", fontsize=fs,
                color=INK, zorder=4)


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, facecolor="white")
    fig.savefig(os.path.join(OUT, name + ".svg"), facecolor="white")
    plt.close(fig)
    print("  ->", name)


# ------------------------------------------------------------------ 图1 功能结构图
def fig1():
    W, H = 14.0, 5.1
    fig, ax = canvas(W, H)
    mods = [
        ("1 用户与认证服务", ["患者实名注册", "医师资质提交", "登录与JWT鉴权", "角色权限分配"]),
        ("2 号源与排班管理", ["科室信息维护", "医师坐诊排班", "号源数量配置", "配置热更新下发"]),
        ("3 预约挂号服务", ["科室日期专家检索", "预约下单与防超卖", "取消与退号", "爽约与黑名单"]),
        ("4 就诊服务", ["候诊叫号队列", "医师接诊处理", "患者病情预览", "就诊记录归档"]),
        ("5 统计与通知", ["预约量统计", "就诊率与利用率", "可视化图表", "站内信与短信"]),
        ("6 平台与运维", ["RESTful 网关", "配置中心", "日志指标链路", "CI/CD 与弹性伸缩"]),
    ]
    xs = [1.35, 3.65, 5.95, 8.25, 10.55, 12.85]

    box(ax, 7.0, 4.62, 6.6, 0.76, "云原生医院门诊预约挂号系统", fs=13, weight="bold", fc="#dbe6f6")
    ax.plot([1.35, 12.85], [3.94, 3.94], color=INK, lw=1.1, zorder=1)
    ax.plot([7.0, 7.0], [4.24, 3.94], color=INK, lw=1.1, zorder=1)

    for x, (name, children) in zip(xs, mods):
        ax.plot([x, x], [3.94, 3.82], color=INK, lw=1.1, zorder=1)
        box(ax, x, 3.37, 2.15, 0.9, name, fs=8.4, fc="#dbe6f6", weight="bold")
        spine = x - 1.26
        ax.plot([x, spine], [2.92, 2.92], color=INK, lw=1.0, zorder=1)
        ax.plot([spine, spine], [2.92, 0.3], color=INK, lw=1.0, zorder=1)
        for i, c in enumerate(children):
            cy = 2.42 - i * 0.68
            box(ax, x + 0.02, cy, 1.86, 0.56, c, fs=7.6, fc=FILL2)
            ax.plot([spine, x - 0.91], [cy, cy], color=INK, lw=1.0, zorder=1)
    save(fig, "fig1_功能结构图")


# ------------------------------------------------------------------ 图2 用例图
def fig2():
    W, H = 15.2, 10.2
    fig, ax = canvas(W, H)
    rect(ax, 2.4, 0.9, 11.3, 8.5, fc="#fbfcfe", ec=BLUE, lw=1.2, z=1)
    ax.text(8.05, 9.06, "“云医约”门诊预约挂号系统", fontsize=10.5, color=BLUE, ha="center",
            va="center", weight="bold")

    colA, colB, colC = 4.9, 8.2, 11.55
    ew, eh = 2.85, 0.62
    A = [(8.6, "实名注册与登录"), (7.8, "科室/号源日历查询"),
         (7.0, "在线预约挂号"), (6.2, "取消与改约"),
         (5.4, "我的预约与违约记录"), (4.6, "个人信息与密码")]
    B = [(7.0, "号源并发控制"), (6.2, "幂等与限流")]
    C = [(8.6, "用户审核与放权"), (7.8, "科室与医生管理"),
         (7.0, "坐诊时间与号量配置"), (6.2, "预约记录管理"),
         (5.4, "统计看板（ECharts）"), (4.6, "站内通知与数据字典")]
    D = [(2.9, "我的排班"), (2.1, "预约单与病情预览"), (1.3, "接诊确认与就诊记录")]

    for y, t in A:
        ell(ax, colA, y, ew, eh, t)
    for y, t in B:
        ell(ax, colB, y, ew, eh, t, fc="#f2f7ff")
    for y, t in C:
        ell(ax, colC, y, ew, eh, t)
    for y, t in D:
        ell(ax, colA, y, ew, eh, t)

    actor(ax, 1.25, 6.55, "患者")
    actor(ax, 1.25, 2.05, "医师")
    actor(ax, 14.15, 6.55, "管理员")

    for y, _ in A + D:
        arrow(ax, [(1.55, y), (colA - ew / 2, y)], head=False, lw=1.0)
    for y, _ in C:
        arrow(ax, [(colC + ew / 2, y), (13.85, y)], head=False, lw=1.0)

    arrow(ax, [(colA + ew / 2, 7.0), (colB - ew / 2, 7.0)], ls="--", color=BLUE, lw=1.0)
    ax.text(6.55, 7.15, "«include»", fontsize=6.8, color=BLUE, ha="center", style="italic")
    arrow(ax, [(colA + ew / 2 - 0.32, 6.79), (colB - ew / 2 + 0.05, 6.34)], ls="--", color=BLUE, lw=1.0)
    ax.text(6.75, 6.48, "«include»", fontsize=6.8, color=BLUE, ha="center", style="italic")

    ax.text(8.05, 0.55, "注：号源并发控制与幂等限流为“预约挂号”的包含用例，由系统内部自动执行，不单独向用户暴露。",
            fontsize=7.2, color=GRAY, ha="center")
    save(fig, "fig2_用例图")


# ------------------------------------------------------------------ 图3 活动图
def fig3():
    W, H = 15.0, 11.0
    fig, ax = canvas(W, H)
    lanes = [("患者", 0.35, 3.85), ("预约服务", 3.85, 7.65),
             ("号源服务（Redis / MySQL）", 7.65, 11.55), ("通知服务", 11.55, 14.65)]
    for i, (name, x0, x1) in enumerate(lanes):
        rect(ax, x0, 0.3, x1 - x0, 10.3, fc="#f7f9fc" if i % 2 == 0 else "#ffffff", ec=BLUE, lw=1.1, z=0)
        ax.text((x0 + x1) / 2, 10.45, name, fontsize=9, color=BLUE, ha="center", va="center", weight="bold")

    xp, xs, xq, xn = 2.1, 5.7, 9.6, 13.1
    # 患者泳道
    ax.add_patch(Circle((xp, 9.85), 0.13, facecolor=INK, edgecolor=INK, zorder=3))
    box(ax, xp, 9.2, 2.9, 0.66, "选择科室、日期与专家", fs=8)
    box(ax, xp, 8.35, 2.9, 0.68, "提交预约请求\n(Idempotency-Key)", fs=7.7)
    box(ax, xp, 5.45, 2.9, 0.72, "收到“号源已满”提示，\n推荐同科室其他专家", fs=7.4)
    box(ax, xp, 2.95, 2.9, 0.64, "支付挂号费（模拟支付）", fs=8)
    box(ax, xp, 2.15, 2.9, 0.62, "查看预约成功信息", fs=8)
    for y in (4.55, 1.58):
        ax.add_patch(Circle((xp, y), 0.17, facecolor="none", edgecolor=INK, lw=1.2, zorder=3))
        ax.add_patch(Circle((xp, y), 0.1, facecolor=INK, edgecolor=INK, zorder=3))

    # 预约服务泳道
    box(ax, xs, 7.85, 3.3, 0.68, "校验 JWT、实名状态与限流", fs=8)
    box(ax, xs, 7.05, 3.3, 0.7, "读取排班与号源余量\n（Redis 缓存优先）", fs=7.7)
    box(ax, xs, 4.45, 3.3, 0.7, "生成预约单（待支付）\n唯一约束保证幂等", fs=7.7)
    box(ax, xs, 3.65, 3.3, 0.7, "投递预约创建事件与\n15 分钟延迟释放消息", fs=7.7)
    box(ax, xs, 2.95, 3.3, 0.62, "支付回调核验，状态置“已预约”", fs=7.4)

    # 号源服务泳道
    box(ax, xq, 6.3, 3.3, 0.74, "获取分布式锁，执行 Lua\n脚本原子校验并预扣号源", fs=7.6)
    diamond(ax, xq, 5.45, 2.0, 0.86, "剩余号量 > 0 ?", fs=7.7)
    box(ax, xq, 4.45, 3.3, 0.7, "号源 -1、写占用记录、释放锁", fs=7.8)

    # 通知服务泳道
    box(ax, xn, 3.65, 2.6, 0.72, "消费事件并发送\n短信 / 站内信", fs=7.7)

    # ---- 连接线 ----
    arrow(ax, [(xp, 9.72), (xp, 9.53)])
    arrow(ax, [(xp, 8.87), (xp, 8.69)])
    arrow(ax, [(xp + 1.45, 8.35), (xs - 1.65, 8.35), (xs - 1.65, 8.19)], label="提交", lx=4.15, ly=8.48)
    arrow(ax, [(xs, 7.51), (xs, 7.4)])
    arrow(ax, [(xs + 1.65, 7.05), (xq - 1.65, 7.05), (xq - 1.65, 6.67)], label="预占号源", lx=7.9, ly=7.16)
    arrow(ax, [(xq, 5.93), (xq, 5.88)])
    # 是：号源充足
    arrow(ax, [(xq, 5.02), (xq, 4.8)], label="是", lx=9.85, ly=4.92)
    # 否：号源售罄
    arrow(ax, [(xq - 1.0, 5.45), (xp + 1.47, 5.45)], label="否", lx=6.3, ly=5.6)
    arrow(ax, [(xp, 5.09), (xp, 4.75)])
    # 预占成功后生成预约单
    arrow(ax, [(xq - 1.65, 4.45), (xs + 1.65, 4.45)], label="预占成功", lx=8.0, ly=4.58)
    arrow(ax, [(xs, 4.1), (xs, 4.0)])
    # 异步通知
    arrow(ax, [(xs + 1.65, 3.65), (xn - 1.3, 3.65)], ls="--", label="异步事件", lx=11.85, ly=3.78)
    # 返回待支付，患者支付
    arrow(ax, [(xs - 1.65, 4.45), (3.2, 4.45), (3.2, 3.28)], label="返回待支付", lx=3.55, ly=4.58)
    arrow(ax, [(xp + 1.45, 2.95), (xs - 1.65, 2.95)], label="支付结果", lx=3.85, ly=3.08)
    # 支付回调后通知患者查看结果
    arrow(ax, [(xs, 2.64), (xs, 2.15), (xp + 1.45, 2.15)], label="结果", lx=4.9, ly=2.28)
    arrow(ax, [(xp, 1.84), (xp, 1.76)])
    save(fig, "fig3_预约挂号活动图")


# ------------------------------------------------------------------ 图4 状态图
def fig4():
    W, H = 13.6, 7.4
    fig, ax = canvas(W, H)
    ax.add_patch(Circle((0.75, 6.3), 0.13, facecolor=INK, edgecolor=INK, zorder=3))

    state(ax, 2.95, 6.3, 2.6, 0.95, "待支付")
    state(ax, 6.95, 6.3, 2.7, 0.95, "已预约（待就诊）")
    state(ax, 11.0, 6.3, 2.7, 0.95, "候诊中")
    state(ax, 2.95, 3.3, 2.6, 0.9, "已取消")
    state(ax, 6.95, 3.3, 2.7, 0.9, "爽约")
    state(ax, 11.0, 3.3, 2.7, 0.9, "就诊中")
    state(ax, 11.0, 0.9, 2.7, 0.9, "已完成")
    ax.add_patch(Circle((12.95, 0.9), 0.18, facecolor="none", edgecolor=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((12.95, 0.9), 0.1, facecolor=INK, edgecolor=INK, zorder=3))

    arrow(ax, [(0.88, 6.3), (1.62, 6.3)], label="提交预约", lx=1.25, ly=6.52, fs=7.0)
    arrow(ax, [(4.25, 6.3), (5.6, 6.3)], label="支付成功", lx=4.92, ly=6.52)
    arrow(ax, [(8.3, 6.3), (9.65, 6.3)], label="就诊日签到", lx=8.98, ly=6.52)
    arrow(ax, [(2.95, 5.82), (2.95, 3.75)], label="15 分钟未支付\n或主动取消", lx=2.95, ly=4.8, fs=6.8)
    arrow(ax, [(6.95, 5.82), (6.95, 3.75)], label="未签到且超时", lx=6.95, ly=4.8, fs=7.0)
    arrow(ax, [(5.6, 6.3), (4.45, 6.3), (4.45, 3.3), (4.25, 3.3)],
          label="就诊前退号", lx=4.72, ly=4.85, rot=90, fs=7.0)
    arrow(ax, [(9.65, 6.3), (8.55, 6.3), (8.55, 3.3), (8.3, 3.3)],
          label="过号/未就诊", lx=8.82, ly=4.85, rot=90, fs=7.0)
    arrow(ax, [(11.0, 5.82), (11.0, 3.75)], label="医师叫号接诊", lx=11.0, ly=4.8, fs=7.0)
    arrow(ax, [(11.0, 2.85), (11.0, 1.35)], label="填写就诊记录\n并归档", lx=11.0, ly=2.1, fs=7.0)
    arrow(ax, [(12.35, 0.9), (12.77, 0.9)])

    ax.text(0.75, 1.55,
            "状态说明：\n"
            "① 号源被预占即生成“待支付”预约单，15 分钟未支付由延迟消息释放号源并置“已取消”；\n"
            "② 就诊日签到后进入“候诊中”，由医师叫号转入“就诊中”；\n"
            "③ 爽约累计 3 次触发黑名单，记入 Patient.爽约次数；\n"
            "④ “已完成”后就诊记录归档，预约单不可再变更。",
            fontsize=7.0, color=GRAY, ha="left", va="center", linespacing=1.7)
    save(fig, "fig4_预约单状态图")


# ------------------------------------------------------------------ 图5 分析类图
def fig5():
    W, H = 14.4, 11.8
    fig, ax = canvas(W, H)
    w = 3.9
    A, B, C = 2.6, 6.8, 11.2

    classbox(ax, 6.8, 10.3, w, "Account 用户账号",
             ["- 账号ID: Long", "- 登录名: String", "- 密码哈希: String(BCrypt)",
              "- 角色: Role", "- 状态: int"], ["+ 登录()", "+ 鉴权()"])
    classbox(ax, A, 8.2, w, "Patient 患者",
             ["- 姓名/性别/出生日期", "- 身份证号后四位", "- 手机号/实名状态",
              "- 爽约次数"], ["+ 实名注册()", "+ 预约挂号()"])
    classbox(ax, 6.8, 8.2, w, "Doctor 医师",
             ["- 姓名/职称/科室ID", "- 执业证号/资质状态", "- 擅长/简介",
              "- 每日限号数"], ["+ 提交资质()", "+ 查看预约单()"])
    classbox(ax, C, 8.2, w, "Admin 管理员",
             ["- 工号/姓名", "- 权限集合", "- 所属院区"], ["+ 审核用户()", "+ 配置号源()"])
    classbox(ax, A, 5.9, w, "Department 科室",
             ["- 科室编码/名称", "- 简介/位置", "- 状态(开诊/停诊)"], ["+ 发布()", "+ 停诊()"])
    classbox(ax, 6.8, 5.9, w, "Schedule 排班",
             ["- 医师ID/科室ID", "- 就诊日期/上午下午时段", "- 状态"], ["+ 生成号源()", "+ 停诊()"])
    classbox(ax, C, 5.9, w, "SlotQuota 号源",
             ["- 排班ID/序号", "- 总号源/剩余号源", "- 版本号 version"], ["+ 预占()", "+ 释放()"])
    classbox(ax, 6.8, 3.4, w, "Appointment 预约单",
             ["- 预约单号/患者ID/号源ID", "- 状态/病情简述(AES-256)", "- 幂等键/创建时间"],
             ["+ 创建()", "+ 取消改约()"])
    classbox(ax, C, 3.4, w, "VisitRecord 就诊记录",
             ["- 预约ID/主诉", "- 诊断/医嘱", "- 就诊时间"], ["+ 归档()"])
    classbox(ax, A, 1.1, w, "Notification 通知",
             ["- 接收人/渠道", "- 模板编号/发送状态", "- 重试次数"], ["+ 发送()"])
    classbox(ax, C, 1.1, w, "AuditLog 审计日志",
             ["- 操作人/动作/IP", "- 结果/耗时", "- 时间戳"], ["+ 记录()"])

    # 关联关系（无箭头，标注多重性）
    arrow(ax, [(6.8, 9.41), (6.8, 9.09)], head=False)          # Account-Doctor
    arrow(ax, [(4.85, 10.3), (0.95, 10.3), (0.95, 8.2), (0.65, 8.2)], head=False)   # Account-Patient
    arrow(ax, [(8.75, 10.3), (13.95, 10.3), (13.95, 8.2), (13.15, 8.2)], head=False)  # Account-Admin
    arrow(ax, [(2.6, 6.79), (2.6, 7.0), (5.35, 7.0), (5.35, 7.31)], head=False)     # Department-Doctor
    arrow(ax, [(6.8, 7.31), (6.8, 6.79)], head=False)          # Doctor-Schedule
    arrow(ax, [(8.75, 5.9), (9.25, 5.9)], head=False)          # Schedule-SlotQuota
    arrow(ax, [(0.65, 7.7), (0.42, 7.7), (0.42, 3.4), (4.85, 3.4)], head=False)     # Patient-Appointment
    arrow(ax, [(11.2, 5.01), (11.2, 4.62), (6.8, 4.62), (6.8, 4.29)], head=False)   # SlotQuota-Appointment
    arrow(ax, [(8.75, 3.4), (9.25, 3.4)], head=False)          # Appointment-VisitRecord
    arrow(ax, [(6.8, 2.51), (6.8, 2.25), (2.6, 2.25), (2.6, 1.99)], head=False)     # Appointment-Notification
    arrow(ax, [(11.2, 7.31), (11.2, 7.12), (3.6, 7.12), (3.6, 6.79)], head=False)   # Admin-Department
    arrow(ax, [(13.15, 8.2), (13.75, 8.2), (13.75, 1.1), (13.15, 1.1)], head=False)  # Admin-AuditLog

    # 多重性标注
    mult = [("1", 6.95, 9.34), ("1", 6.95, 9.15),
            ("1", 0.92, 8.32), ("1", 13.92, 8.32),
            ("1", 2.74, 6.95), ("*", 5.15, 7.14),
            ("1", 6.93, 7.24), ("*", 6.93, 6.86),
            ("1", 8.78, 5.99), ("*", 9.22, 5.99),
            ("1", 0.95, 7.62), ("*", 4.78, 3.32),
            ("1", 11.05, 5.0), ("0..1", 7.05, 4.5),
            ("1", 8.85, 3.56), ("0..1", 9.15, 3.56),
            ("1", 6.9, 2.5), ("*", 2.55, 2.32),
            ("1", 11.05, 7.22), ("*", 3.55, 6.95),
            ("1", 13.3, 8.12), ("*", 13.3, 1.18)]
    for t, x, y in mult:
        ax.text(x, y, t, fontsize=6.6, color=GRAY, ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="square,pad=0.05", fc=WHITE, ec="none", alpha=0.9))
    save(fig, "fig5_分析类图")


# ------------------------------------------------------------------ 图6 顺序图
def fig6():
    W, H = 16.8, 11.0
    fig, ax = canvas(W, H)
    parts = [(1.35, "患者客户端"), (3.85, "API 网关"), (6.55, "预约服务"),
             (9.15, "号源服务"), (11.55, "Redis 号源缓存"),
             (13.75, "MySQL"), (15.55, "消息队列 / 通知服务")]
    top, bottom = 10.5, 2.35
    for x, name in parts:
        box(ax, x, top, 2.05, 0.56, name, fs=7.8, fc="#dbe6f6", weight="bold")
        ax.plot([x, x], [top - 0.28, bottom], color=GRAY, lw=0.9, ls=(0, (4, 3)), zorder=1)

    msgs = [
        (1.35, 3.85, "（1）POST /api/v1/appointments（JWT + Idempotency-Key）", "sync"),
        (3.85, 6.55, "（2）鉴权、限流通过后转发请求", "sync"),
        (6.55, 11.55, "（3）GET 号源余量（缓存优先）", "sync"),
        (11.55, 6.55, "（4）返回余量", "ret"),
        (6.55, 9.15, "（5）预占号源(scheduleId, slotId)", "sync"),
        (9.15, 11.55, "（6）EVAL 脚本：校验并原子 DECR", "sync"),
        (11.55, 9.15, "（7）余量-1（或 -1 表示售罄）", "ret"),
        (9.15, 13.75, "（8）UPDATE 号源 SET remain=remain-1 WHERE id=? AND version=?\n        并写入号源占用记录", "sync"),
        (13.75, 9.15, "（9）影响行数 = 1", "ret"),
        (9.15, 6.55, "（10）预占成功", "ret"),
        (6.55, 13.75, "（11）INSERT 预约单（唯一索引 patient_id + slot_id）", "sync"),
        (13.75, 6.55, "（12）插入成功（重复则命中唯一索引，按幂等返回原单）", "ret"),
        (6.55, 15.55, "（13）投递预约创建事件 + 15 分钟延迟释放消息", "async"),
        (6.55, 3.85, "（14）201 Created {orderNo, status = 待支付}", "ret"),
        (3.85, 1.35, "（15）预约成功页（含待支付入口）", "ret"),
        (15.55, 1.35, "（16）短信 / 站内信通知（异步最终一致）", "async"),
    ]
    y = 9.9
    for x1, x2, text, kind in msgs:
        ls = "--" if kind == "async" else "-"
        arrow(ax, [(x1, y), (x2, y)], ls=ls, lw=1.0)
        ax.text((x1 + x2) / 2, y + 0.13, text, fontsize=6.9, color=INK, ha="center",
                va="bottom", zorder=4, linespacing=1.35)
        y -= 0.47

    # 激活条（控制焦点）
    ax.add_patch(Rectangle((6.47, 3.55), 0.16, 6.05, facecolor="#ffe9c7", edgecolor=ORANGE, lw=0.8, zorder=2))
    ax.add_patch(Rectangle((9.07, 6.35), 0.16, 2.6, facecolor="#ffe9c7", edgecolor=ORANGE, lw=0.8, zorder=2))

    ax.text(0.35, 1.75,
            "备选流：第（7）步返回售罄 → 第（10）步号源服务直接返回 OUT_OF_STOCK，预约服务不生成预约单，"
            "向客户端返回 HTTP 409\n及同科室可预约专家列表；"
            "第（11）步命中唯一索引时按幂等语义返回原预约单，不产生重复占号。灰色虚线表示异步消息。",
            fontsize=7.2, color=GRAY, ha="left", va="center", linespacing=1.7)
    save(fig, "fig6_预约挂号顺序图")


# ------------------------------------------------------------------ 图7 部署图
def fig7():
    W, H = 15.8, 10.35
    fig, ax = canvas(W, H)

    # 用户端
    rect(ax, 0.45, 6.7, 3.2, 3.4, fc="#f7f9fc", ec=BLUE, lw=1.1)
    ax.text(2.05, 9.82, "用户端", fontsize=8.6, color=BLUE, ha="center", weight="bold")
    for i, t in enumerate(["患者端 SPA（Vue3）", "医师工作站", "管理后台", "移动端 H5"]):
        box(ax, 2.05, 9.25 - i * 0.72, 2.75, 0.6, t, fs=7.6, fc=WHITE)

    # 接入层
    box(ax, 7.1, 9.55, 5.2, 0.7, "负载均衡 SLB / Nginx Ingress", fs=8.4, fc="#dbe6f6", weight="bold")

    # K8s 集群
    rect(ax, 4.15, 1.0, 7.5, 7.9, fc="#f7f9fc", ec=BLUE, lw=1.3, z=0)
    ax.text(4.4, 8.62, "Kubernetes 集群（命名空间 hospital-prod）", fontsize=8.4, color=BLUE,
            ha="left", va="center", weight="bold")
    svc = [("api-gateway ×2", 5.95, 7.65), ("auth-service ×2", 5.95, 6.8), ("schedule-service ×2", 5.95, 5.95),
           ("appointment-service ×3", 9.75, 7.65), ("report-service ×2", 9.75, 6.8),
           ("notification-service ×2", 9.75, 5.95)]
    for t, x, y in svc:
        box(ax, x, y, 3.3, 0.6, "Deployment · " + t, fs=7.2, fc=WHITE)
    box(ax, 7.9, 5.05, 6.9, 0.52, "HPA 弹性伸缩 · Service · ConfigMap（配置热更新）· Secret", fs=7.2, fc=FILL2)
    box(ax, 7.9, 4.35, 6.9, 0.52, "Prometheus · Grafana · Loki · Tempo（指标 / 日志 / 链路）", fs=7.2, fc=FILL2)
    box(ax, 7.9, 3.35, 6.9, 0.55, "MySQL 主从（StatefulSet + PVC）· Redis Cluster · RabbitMQ", fs=7.2, fc=FILL2)
    box(ax, 7.9, 2.6, 6.9, 0.52, "对象存储 MinIO（资质证明、头像等非结构化数据）", fs=7.2, fc=FILL2)
    box(ax, 7.9, 1.6, 6.9, 0.52, "前端静态资源由 Ingress + 对象存储托管，前后端独立部署", fs=7.2, fc=FILL2)

    # 外部服务
    rect(ax, 12.05, 4.5, 3.35, 4.4, fc="#fbfcfe", ec="#0f6674", lw=1.1)
    ax.text(13.72, 8.6, "外部服务（模拟）", fontsize=8.2, color="#0f6674", ha="center", weight="bold")
    for i, t in enumerate(["短信网关（模拟）", "支付网关（模拟）", "实名核验接口（模拟）", "医保结算接口（预留）"]):
        box(ax, 13.72, 8.0 - i * 0.8, 2.9, 0.62, t, fs=7.4, fc=WHITE, ec="#0f6674")
    ax.text(13.72, 4.92, "接口规范：HTTPS + JSON，超时 3s，\n失败重试 3 次并熔断降级", fontsize=6.8,
            color=GRAY, ha="center", va="center")

    # 持续交付
    rect(ax, 0.45, 1.0, 3.2, 5.0, fc="#fbfcfe", ec=BLUE, lw=1.1)
    ax.text(2.05, 5.72, "持续交付流水线", fontsize=8.4, color=BLUE, ha="center", weight="bold")
    for i, t in enumerate(["GitHub 仓库\n（代码 / 文档 / 图源）", "GitHub Actions\n构建 + 单测 + JaCoCo",
                           "GHCR 镜像仓库", "Argo CD 拉取并部署"]):
        box(ax, 2.05, 5.1 - i * 1.05, 2.8, 0.78, t, fs=7.2, fc=WHITE)

    # 连接线
    arrow(ax, [(3.65, 9.55), (4.5, 9.55)], lw=1.0)
    ax.text(4.05, 9.72, "HTTPS", fontsize=6.8, color=GRAY, ha="center")
    arrow(ax, [(7.9, 9.2), (7.9, 8.93)], lw=1.0)
    ax.text(8.05, 9.06, "HTTP/HTTPS", fontsize=6.8, color=GRAY, ha="left")
    arrow(ax, [(3.65, 1.95), (4.15, 1.95)], lw=1.0)
    ax.text(3.9, 2.2, "kubectl\n/ ArgoCD", fontsize=6.2, color=GRAY, ha="center", linespacing=1.4)
    ax.text(13.72, 2.7, "数据库每日全量备份 + binlog 增量，\n保留 7 天；配置与密钥由 Secret 管理", fontsize=6.8, color=GRAY, ha="center", va="center", linespacing=1.6)
    save(fig, "fig7_部署图")


def main():
    print("生成图中 ...")
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6(); fig7()
    print("输出目录:", OUT)


if __name__ == "__main__":
    main()
