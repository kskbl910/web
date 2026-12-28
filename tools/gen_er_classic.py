# -*- coding: utf-8 -*-
"""把 9 张核心表的物理关系图重绘为经典 Chen E-R 图。
矩形=实体，椭圆=属性（主键下划线），菱形=联系，1/N=基数。
外键不在属性中重复绘制，统一抽象为实体间联系。
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, Polygon, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs",
                                      "02-需求规格说明书", "diagrams"))

INK = "#223044"
LINE = "#64748B"
E_FILL = "#EAF1FB"
E_EDGE = "#2F5597"
A_FILL = "#FFFFFF"
A_EDGE = "#8A97A8"
R_FILL = "#FFF4D6"
R_EDGE = "#BF8F00"
NOTE_FILL = "#F6F8FB"
NOTE_EDGE = "#B8C2D1"

fig, ax = plt.subplots(figsize=(19.2, 12.6), dpi=200)
ax.set_xlim(-3.8, 28.0)
ax.set_ylim(-2.55, 15.6)
ax.axis("off")

PK_TEXTS = []


def disp_len(s):
    return sum(2 if ord(c) > 127 else 1 for c in s)


def line(p1, p2, color=LINE, lw=1.2, ls="-", z=1):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw, ls=ls, zorder=z)


def cardinality(p_ent, p_rel, card, w, h):
    """把基数标在实体边框外、朝向联系的一侧。"""
    dx, dy = p_rel[0] - p_ent[0], p_rel[1] - p_ent[1]
    if dx == 0 and dy == 0:
        return
    tx = (w / 2) / abs(dx) if dx else float("inf")
    ty = (h / 2) / abs(dy) if dy else float("inf")
    k = min(tx, ty)
    bx, by = p_ent[0] + dx * k, p_ent[1] + dy * k
    norm = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / norm, dy / norm
    x, y = bx + ux * 0.24, by + uy * 0.24
    ax.text(x, y, card, fontsize=10.5, fontweight="bold", color="#B42318",
            ha="center", va="center", zorder=5,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))


def entity(x, y, cn, en, w=2.55, h=0.78):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h,
                           fc=E_FILL, ec=E_EDGE, lw=1.7, zorder=3))
    ax.text(x, y + 0.08, cn, fontsize=11.5, fontweight="bold", color=E_EDGE,
            ha="center", va="center", zorder=4)
    ax.text(x, y - 0.22, en, fontsize=8.2, color="#42526B",
            ha="center", va="center", zorder=4, family="Consolas")
    return (x, y, w, h)


def relation(x, y, name, w=1.55, h=0.82):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, fc=R_FILL, ec=R_EDGE, lw=1.5, zorder=3))
    ax.text(x, y, name, fontsize=10, fontweight="bold", color="#7A5200",
            ha="center", va="center", zorder=4)
    return (x, y)


def attribute(ent, x, y, label, pk=False, w=None):
    # 先画连接线（椭圆后画，盖住伸入椭圆的线）
    line(ent, (x, y), lw=1.0, z=1)
    if w is None:
        w = 0.34 + disp_len(label) * 0.092
    h = 0.46
    ax.add_patch(Ellipse((x, y), w, h, fc=A_FILL, ec=A_EDGE, lw=1.1, zorder=3))
    t = ax.text(x, y, label, fontsize=8.8, color=INK, ha="center", va="center", zorder=4)
    if pk:
        PK_TEXTS.append(t)
    return (x, y)


def connect_pair(ent, rel, card_ent):
    line((ent[0], ent[1]), rel, z=1)
    cardinality((ent[0], ent[1]), rel, card_ent, ent[2], ent[3])


# ---------------- 实体 ----------------
D = entity(2.2, 12.6, "科室", "department")
U = entity(11.5, 12.6, "用户", "sys_user")
N = entity(18.7, 12.6, "站内消息", "notification", w=2.75)
DOC = entity(2.2, 8.9, "医师", "doctor")
SCH = entity(2.2, 5.7, "排班", "doctor_schedule", w=2.75)
SLOT = entity(2.2, 2.7, "号源", "slot_quota")
APP = entity(8.9, 2.7, "预约单", "appointment", w=2.75)
VIS = entity(15.0, 2.7, "就诊记录", "visit_record", w=2.75)
PAT = entity(21.0, 6.3, "就诊人", "patient")

# ---------------- 联系（菱形） ----------------
R_DEPT_DOC = relation(2.2, 10.75, "归属")
R_USER_DOC = relation(6.9, 10.75, "账号")
R_USER_MSG = relation(15.35, 12.6, "接收")
R_USER_PAT = relation(16.4, 9.45, "拥有")
R_DOC_SCH = relation(2.2, 7.3, "排班")
R_SCH_SLOT = relation(2.2, 4.2, "放号")
R_SLOT_APP = relation(5.55, 2.7, "占用")
R_APP_VIS = relation(12.0, 2.7, "生成")
R_PAT_APP = relation(15.7, 4.45, "预约")

pairs = [
    (D, R_DEPT_DOC, "1"), (DOC, R_DEPT_DOC, "N"),
    (U, R_USER_DOC, "1"), (DOC, R_USER_DOC, "1"),
    (U, R_USER_MSG, "1"), (N, R_USER_MSG, "N"),
    (U, R_USER_PAT, "1"), (PAT, R_USER_PAT, "1"),
    (DOC, R_DOC_SCH, "1"), (SCH, R_DOC_SCH, "N"),
    (SCH, R_SCH_SLOT, "1"), (SLOT, R_SCH_SLOT, "N"),
    (SLOT, R_SLOT_APP, "1"), (APP, R_SLOT_APP, "N"),
    (APP, R_APP_VIS, "1"), (VIS, R_APP_VIS, "1"),
    (PAT, R_PAT_APP, "1"), (APP, R_PAT_APP, "N"),
]
for e, r, c in pairs:
    connect_pair(e, r, c)

# ---------------- 属性 ----------------
# 科室
attribute(D, -0.9, 14.45, "主键 id", pk=True)
attribute(D, 1.15, 14.45, "科室编码 code（唯一）")
attribute(D, 3.55, 14.45, "科室名称 name")
attribute(D, 5.35, 14.45, "状态 status")
# 用户
attribute(U, 8.35, 14.45, "主键 id", pk=True)
attribute(U, 10.55, 14.45, "登录名 username（唯一）")
attribute(U, 13.05, 14.45, "角色 role")
attribute(U, 14.75, 14.45, "状态 status")
# 消息
attribute(N, 16.55, 14.45, "主键 id", pk=True)
attribute(N, 18.7, 14.45, "类型 type")
attribute(N, 20.75, 14.45, "已读标志 read_flag")
# 医师
attribute(DOC, -1.35, 9.75, "主键 id", pk=True)
attribute(DOC, -1.35, 8.9, "医师工号 doctor_no（唯一）")
attribute(DOC, -1.35, 8.05, "职称 title")
# 排班
attribute(SCH, -1.45, 6.65, "主键 id", pk=True)
attribute(SCH, -1.45, 5.95, "出诊日期 work_date")
attribute(SCH, -1.45, 5.25, "时段 period")
attribute(SCH, -1.45, 4.55, "状态 status")
# 号源
attribute(SLOT, -1.45, 3.65, "主键 id", pk=True)
attribute(SLOT, -1.45, 2.95, "总号量 quota_total")
attribute(SLOT, -1.45, 2.25, "剩余号量 remain")
attribute(SLOT, -1.45, 1.55, "乐观锁版本 version")
# 预约单
attribute(APP, 6.35, 1.55, "主键 id", pk=True)
attribute(APP, 11.45, 1.55, "状态 status")
attribute(APP, 8.9, 0.85, "活动日唯一键 active_day_key（唯一）", w=4.55)
attribute(APP, 8.9, 0.15, "病情密文 condition_cipher", w=3.55)
# 就诊记录
attribute(VIS, 15.0, 1.25, "主键 id", pk=True)
attribute(VIS, 15.0, 0.55, "诊断 diagnosis", w=2.7)
# 就诊人
attribute(PAT, 24.35, 7.35, "主键 id", pk=True)
attribute(PAT, 24.35, 6.6, "就诊卡号 patient_no（唯一）", w=3.5)
attribute(PAT, 24.35, 5.85, "爽约次数 no_show_count", w=3.0)
attribute(PAT, 24.35, 5.1, "限制截止 restrict_until", w=3.0)

# ---------------- 标题与说明 ----------------
ax.text(11, 15.25, "“云医约”门诊预约挂号系统经典 E-R 图（核心 9 实体）",
        fontsize=16, fontweight="bold", color=INK, ha="center", va="center")

note = (
    "说明：① 原表外键 user_id、department_id、receiver_id、account_user_id、doctor_id、schedule_id、slot_id、patient_id、appointment_id "
    "已抽象为上述 9 个联系，不再作为实体属性重复绘制；1 与 N 表示一对多基数，1—1 表示唯一外键对应的一对一联系。\n"
    "② 预约单约束：uk_apt_patient_slot(patient_id, slot_id) 防止同一号源重复预约；active_day_key 仅对活动单（非 CANCELLED/NO_SHOW）生成“就诊人-科室-日期”唯一值，\n"
    "    实现同一就诊人同科室同日限约 1 号（C-03），取消或爽约后该键置空，号源回池并允许再次预约/改约。\n"
    "③ 占用流水 slot_occupancy、系统参数 sys_config、数据字典 dict_item、停诊申请 suspend_request、审计日志 audit_log 共 5 张支撑表未在本核心图展开。"
)
ax.add_patch(FancyBboxPatch((-3.55, -2.25), 28.9, 1.35,
                            boxstyle="round,pad=0.12", fc=NOTE_FILL,
                            ec=NOTE_EDGE, lw=1.0, zorder=2))
ax.text(-3.25, -1.12, note, fontsize=8.8, color="#334155",
        ha="left", va="top", linespacing=1.55, zorder=4)

# 主键下划线（渲染后按文本实际范围绘制）
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
inv = ax.transData.inverted()
for t in PK_TEXTS:
    bbox = t.get_window_extent(renderer=renderer)
    (x0, y0), (x1, y1) = inv.transform([(bbox.x0, bbox.y0), (bbox.x1, bbox.y0)])
    ax.plot([x0, x1], [y0 - 0.055, y0 - 0.055], color=INK, lw=1.1, zorder=5)

png = os.path.join(OUT_DIR, "fig8_经典ER图.png")
svg = os.path.join(OUT_DIR, "fig8_经典ER图.svg")
plt.savefig(png, bbox_inches="tight", facecolor="white")
plt.savefig(svg, bbox_inches="tight", facecolor="white")
print("saved:", png)
print("saved:", svg)
