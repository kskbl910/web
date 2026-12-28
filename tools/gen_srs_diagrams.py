# -*- coding: utf-8 -*-
"""按《项目开发计划书》口径重绘需求规格说明书中的活动图、状态图、顺序图：
无在线支付、无延迟消息，通知为站内消息；并发方案为 Lua + 唯一索引 + 乐观锁。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_diagrams import (canvas, box, rect, arrow, diamond, state, save,
                          INK, BLUE, FILL, FILL2, ORANGE, GRAY, WHITE)
from matplotlib.patches import Circle, Rectangle


def fig3():
    W, H = 15.0, 10.2
    fig, ax = canvas(W, H)
    lanes = [("患者", 0.35, 3.85), ("预约服务", 3.85, 7.65),
             ("号源服务（Redis / MySQL）", 7.65, 11.55), ("站内消息", 11.55, 14.65)]
    for i, (name, x0, x1) in enumerate(lanes):
        rect(ax, x0, 0.3, x1 - x0, 9.5, fc="#f7f9fc" if i % 2 == 0 else "#ffffff",
             ec=BLUE, lw=1.1, z=0)
        ax.text((x0 + x1) / 2, 9.95, name, fontsize=9, color=BLUE,
                ha="center", va="center", weight="bold")

    xp, xs, xq, xn = 2.1, 5.7, 9.6, 13.1
    # 患者
    ax.add_patch(Circle((xp, 9.4), 0.13, facecolor=INK, edgecolor=INK, zorder=3))
    box(ax, xp, 8.75, 2.9, 0.62, "选择科室、日期与上午/下午时段", fs=7.8)
    box(ax, xp, 7.95, 2.9, 0.66, "提交预约请求\n(Idempotency-Key)", fs=7.7)
    box(ax, xp, 5.55, 2.9, 0.72, "提示号源已满，\n推荐同科室其他时段", fs=7.4)
    box(ax, xp, 2.95, 2.9, 0.64, "查看预约成功结果", fs=8)
    ax.add_patch(Circle((xp, 4.75), 0.16, facecolor="none", edgecolor=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((xp, 4.75), 0.09, facecolor=INK, edgecolor=INK, zorder=3))
    ax.add_patch(Circle((xp, 2.15), 0.16, facecolor="none", edgecolor=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((xp, 2.15), 0.09, facecolor=INK, edgecolor=INK, zorder=3))

    # 预约服务
    box(ax, xs, 7.55, 3.3, 0.68, "校验 JWT、限流与限约规则\n(同科室同日限 1 号)", fs=7.3)
    box(ax, xs, 6.75, 3.3, 0.66, "读取号源日历余量\n（Redis 缓存优先）", fs=7.6)
    box(ax, xs, 4.35, 3.3, 0.72, "生成预约单（已预约）\n唯一索引保证幂等", fs=7.6)
    box(ax, xs, 3.5, 3.3, 0.62, "写入站内通知（预约成功）", fs=7.7)

    # 号源服务
    box(ax, xq, 6.05, 3.3, 0.74, "获取分布式锁，Lua 脚本\n原子校验并扣减号源", fs=7.5)
    diamond(ax, xq, 5.2, 2.0, 0.86, "剩余号量 > 0 ?", fs=7.7)
    box(ax, xq, 4.35, 3.3, 0.7, "号源 -1、写占用记录、释放锁", fs=7.7)

    # 通知
    box(ax, xn, 3.5, 2.6, 0.66, "患者站内信/就诊提醒", fs=7.6)

    # 连线
    arrow(ax, [(xp, 9.27), (xp, 9.06)])
    arrow(ax, [(xp, 8.44), (xp, 8.28)])
    arrow(ax, [(xp + 1.45, 7.95), (xs - 1.65, 7.95), (xs - 1.65, 7.89)],
          label="提交", lx=4.15, ly=8.08)
    arrow(ax, [(xs, 7.21), (xs, 7.08)])
    arrow(ax, [(xs + 1.65, 6.75), (xq - 1.65, 6.75), (xq - 1.65, 6.42)],
          label="预占号源", lx=7.9, ly=6.88)
    arrow(ax, [(xq, 5.68), (xq, 5.63)])
    arrow(ax, [(xq, 4.77), (xq, 4.7)], label="是", lx=9.85, ly=4.86)
    arrow(ax, [(xq - 1.0, 5.2), (xp + 1.47, 5.55)], label="否", lx=6.2, ly=5.45)
    arrow(ax, [(xp, 5.19), (xp, 4.91)])
    arrow(ax, [(xq - 1.65, 4.35), (xs + 1.65, 4.35)], label="扣减成功", lx=8.0, ly=4.48)
    arrow(ax, [(xs, 3.99), (xs, 3.81)])
    arrow(ax, [(xs + 1.65, 3.5), (xn - 1.3, 3.5)], ls="--", label="异步", lx=11.85, ly=3.63)
    arrow(ax, [(xs - 1.65, 4.35), (3.2, 4.35), (3.2, 3.27)], label="返回预约结果", lx=3.7, ly=4.48)
    arrow(ax, [(xp, 2.63), (xp, 2.29)])
    save(fig, "fig3_预约挂号活动图")


def fig4():
    W, H = 13.6, 7.2
    fig, ax = canvas(W, H)
    ax.add_patch(Circle((0.75, 5.9), 0.13, facecolor=INK, edgecolor=INK, zorder=3))

    state(ax, 2.95, 5.9, 2.7, 0.95, "已预约（待就诊）")
    state(ax, 6.95, 5.9, 2.5, 0.95, "候诊中")
    state(ax, 10.85, 5.9, 2.3, 0.95, "就诊中")
    state(ax, 2.95, 3.1, 2.7, 0.9, "已取消")
    state(ax, 6.95, 3.1, 2.5, 0.9, "爽约")
    state(ax, 10.85, 3.1, 2.3, 0.9, "已完成")
    ax.add_patch(Circle((12.75, 3.1), 0.18, facecolor="none", edgecolor=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((12.75, 3.1), 0.1, facecolor=INK, edgecolor=INK, zorder=3))

    arrow(ax, [(0.88, 5.9), (1.6, 5.9)], label="预约成功", lx=1.25, ly=6.12, fs=7.0)
    arrow(ax, [(4.3, 5.9), (5.7, 5.9)], label="就诊日签到", lx=5.0, ly=6.12, fs=7.0)
    arrow(ax, [(8.2, 5.9), (9.7, 5.9)], label="医师叫号接诊", lx=8.95, ly=6.12, fs=7.0)
    arrow(ax, [(10.85, 5.42), (10.85, 3.55)], label="提交就诊记录并归档", lx=10.85, ly=4.5, fs=6.9)
    arrow(ax, [(12.0, 3.1), (12.57, 3.1)])

    arrow(ax, [(2.95, 5.42), (2.95, 3.55)], label="就诊前取消/改约\n号源回池", lx=2.95, ly=4.5, fs=6.9)
    arrow(ax, [(6.95, 5.42), (6.95, 3.55)], label="超时未签到", lx=6.95, ly=4.55, fs=7.0)
    arrow(ax, [(7.9, 5.55), (7.9, 4.0), (7.5, 3.55)], label="过号", lx=8.15, ly=4.7, fs=7.0)

    ax.text(0.75, 1.35,
            "状态说明：\n"
            "① 号源扣减成功即生成“已预约”预约单，本系统不涉及在线支付；\n"
            "② 就诊前可取消或改约，取消后号源立即回池可再次预约；\n"
            "③ 30 天内爽约 3 次暂停预约权限 7 天，爽约由签到/叫号记录自动判定；\n"
            "④ “已完成”后就诊记录归档，预约单不可再变更。",
            fontsize=7.0, color=GRAY, ha="left", va="center", linespacing=1.7)
    save(fig, "fig4_预约单状态图")


def fig6():
    W, H = 16.8, 10.6
    fig, ax = canvas(W, H)
    parts = [(1.35, "患者浏览器"), (3.85, "Nginx"), (6.55, "预约服务"),
             (9.15, "号源服务"), (11.55, "Redis"),
             (13.75, "MySQL"), (15.55, "站内消息服务")]
    top, bottom = 10.1, 2.55
    for x, name in parts:
        box(ax, x, top, 1.72, 0.56, name, fs=7.4, fc="#dbe6f6", weight="bold")
        ax.plot([x, x], [top - 0.28, bottom], color=GRAY, lw=0.9, ls=(0, (4, 3)), zorder=1)

    msgs = [
        (1.35, 3.85, "（1）POST /api/appointments（JWT + 幂等令牌）", "sync"),
        (3.85, 6.55, "（2）limit_req 限流、鉴权通过后转发", "sync"),
        (6.55, 11.55, "（3）查询号源日历余量（缓存优先）", "sync"),
        (11.55, 6.55, "（4）返回余量", "ret"),
        (6.55, 9.15, "（5）预占号源(scheduleId, slotId)", "sync"),
        (9.15, 11.55, "（6）Lua 脚本校验并原子扣减", "sync"),
        (11.55, 9.15, "（7）余量-1（售罄返回 -1）", "ret"),
        (9.15, 13.75, "（8）UPDATE slot SET remain=remain-1,version=version+1\n        并写号源占用记录（乐观锁）", "sync"),
        (13.75, 9.15, "（9）影响行数 = 1", "ret"),
        (9.15, 6.55, "（10）扣减成功", "ret"),
        (6.55, 13.75, "（11）INSERT 预约单（唯一索引 就诊人+排班/号源）", "sync"),
        (13.75, 6.55, "（12）成功；重复提交命中唯一索引，按幂等返回原单", "ret"),
        (6.55, 15.55, "（13）写入站内消息（预约成功/就诊提醒）", "async"),
        (6.55, 3.85, "（14）201 Created {orderNo, status=已预约}", "ret"),
        (3.85, 1.35, "（15）预约成功页，可在“我的预约”取消或改约", "ret"),
        (15.55, 1.35, "（16）患者下次进入系统时看到站内通知", "async"),
    ]
    y = 9.5
    for x1, x2, text, kind in msgs:
        ls = "--" if kind == "async" else "-"
        arrow(ax, [(x1, y), (x2, y)], ls=ls, lw=1.0)
        ax.text((x1 + x2) / 2, y + 0.13, text, fontsize=6.9, color=INK,
                ha="center", va="bottom", zorder=4, linespacing=1.35)
        y -= 0.44

    ax.add_patch(Rectangle((6.47, 3.5), 0.16, 5.7, facecolor="#ffe9c7",
                           edgecolor=ORANGE, lw=0.8, zorder=2))
    ax.add_patch(Rectangle((9.07, 6.1), 0.16, 2.5, facecolor="#ffe9c7",
                           edgecolor=ORANGE, lw=0.8, zorder=2))

    ax.text(0.35, 1.85,
            "备选流：第（7）步售罄时返回 OUT_OF_STOCK，预约服务不生成预约单，HTTP 409 并推荐同科室其他时段；"
            "第（11）步命中唯一索引时按幂等语义返回原预约单。虚线表示站内消息等异步旁路，不阻塞预约主流程。",
            fontsize=7.2, color=GRAY, ha="left", va="center", linespacing=1.7)
    save(fig, "fig6_预约挂号顺序图")


if __name__ == "__main__":
    fig3()
    fig4()
    fig6()
    print("srs diagrams redrawn")
