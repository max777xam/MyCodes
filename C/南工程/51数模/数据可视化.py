<<<<<<< HEAD
"""
2026 五一杯 B 题：多工序协同作业问题 —— 基础数据可视化
每张图独立保存为单独 PNG 文件（不使用子图）
"""

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ============================================================
# 全局样式（科研蓝白）
# ============================================================
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110
plt.rcParams["savefig.dpi"] = 220
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

C_DARK = "#1f4e79"
C_MID = "#2e75b6"
C_LIGHT = "#5b9bd5"
C_PALER = "#9dc3e6"
C_PALEST = "#deebf7"
C_ACCENT = "#c55a11"
C_RED = "#a5252b"
C_GREY = "#6f6f6f"

PALETTE_WS = {
    "A": "#1f4e79",
    "B": "#2e75b6",
    "C": "#5b9bd5",
    "D": "#9dc3e6",
    "E": "#bdd7ee",
}
PALETTE_EQ = {
    "自动化输送臂": "#1f4e79",
    "工业清洗机": "#2e75b6",
    "精密灌装机": "#5b9bd5",
    "自动传感多功能机": "#c55a11",
    "高速抛光机": "#a5252b",
}

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)


# ============================================================
# 数据
# ============================================================
# (车间, 工序号, 工序名, [(设备, 效率 m³/h), ...], 工程量 m³)
processes_raw = [
    ("A", "A1", "缺陷填补", [("精密灌装机", 200), ("自动化输送臂", 250)], 300),
    ("A", "A2", "表面整平", [("高速抛光机", 100), ("工业清洗机", 250)], 500),
    ("A", "A3", "强度检测", [("自动传感多功能机", 100)], 500),
    ("B", "B1", "表面清理", [("工业清洗机", 100)], 120),
    ("B", "B2", "垫层构筑", [("精密灌装机", 200), ("自动化输送臂", 300)], 1500),
    ("B", "B3", "表面密封", [("精密灌装机", 350)], 360),
    ("B", "B4", "表面整平", [("高速抛光机", 120), ("自动传感多功能机", 100)], 360),
    ("C", "C1", "旧涂层剥离", [("工业清洗机", 250), ("自动化输送臂", 250)], 720),
    ("C", "C2", "基底填充", [("精密灌装机", 350)], 720),
    ("C", "C3", "密封覆盖", [("精密灌装机", 200), ("自动化输送臂", 250)], 360),
    ("C", "C4", "表面研磨", [("高速抛光机", 120), ("工业清洗机", 100)], 400),
    ("C", "C5", "质量检测", [("自动传感多功能机", 100)], 400),
    ("D", "D1", "碎屑清理", [("工业清洗机", 250)], 600),
    ("D", "D2", "基底固化", [("精密灌装机", 200), ("自动化输送臂", 300)], 800),
    ("D", "D3", "表面密封", [("精密灌装机", 350)], 450),
    ("D", "D4", "表面整平", [("高速抛光机", 120), ("自动传感多功能机", 300)], 1500),
    ("D", "D5", "承载检测", [("自动传感多功能机", 300)], 1500),
    ("D", "D6", "边缘修整", [("高速抛光机", 100)], 700),
    ("E", "E1", "基础处理", [("工业清洗机", 250)], 1000),
    ("E", "E2", "表面密封", [("精密灌装机", 350)], 600),
    ("E", "E3", "稳定性检测", [("自动传感多功能机", 300), ("工业清洗机", 100)], 600),
]

# 班组配置
equipment_config = pd.DataFrame(
    [
        {"设备": "自动化输送臂", "班组1": 4, "班组2": 4, "移动速度": 2, "单价": 50000},
        {"设备": "工业清洗机", "班组1": 5, "班组2": 5, "移动速度": 2, "单价": 40000},
        {"设备": "精密灌装机", "班组1": 5, "班组2": 5, "移动速度": 2, "单价": 35000},
        {
            "设备": "自动传感多功能机",
            "班组1": 1,
            "班组2": 1,
            "移动速度": 2,
            "单价": 80000,
        },
        {"设备": "高速抛光机", "班组1": 1, "班组2": 1, "移动速度": 2, "单价": 75000},
    ]
)

# 距离表（无向图）
nodes = ["班组1", "班组2", "A", "B", "C", "D", "E"]
dist_pairs = {
    ("班组1", "A"): 400,
    ("班组1", "B"): 620,
    ("班组1", "C"): 460,
    ("班组1", "D"): 710,
    ("班组1", "E"): 400,
    ("班组2", "A"): 500,
    ("班组2", "B"): 460,
    ("班组2", "C"): 620,
    ("班组2", "D"): 680,
    ("班组2", "E"): 550,
    ("A", "B"): 1020,
    ("A", "C"): 1050,
    ("A", "D"): 900,
    ("A", "E"): 1400,
    ("B", "C"): 1100,
    ("B", "D"): 1630,
    ("B", "E"): 720,
    ("C", "D"): 520,
    ("C", "E"): 850,
    ("D", "E"): 1030,
}

dist_mat = np.zeros((len(nodes), len(nodes)))
for i, a in enumerate(nodes):
    for j, b in enumerate(nodes):
        if a == b:
            continue
        if (a, b) in dist_pairs:
            dist_mat[i, j] = dist_pairs[(a, b)]
        elif (b, a) in dist_pairs:
            dist_mat[i, j] = dist_pairs[(b, a)]


# ============================================================
# 公共样式工具
# ============================================================
def style_ax(ax, title=None, xlabel=None, ylabel=None, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#444")
    ax.spines["bottom"].set_color("#444")
    ax.tick_params(colors="#444")
    if title:
        ax.set_title(title, fontsize=14, color=C_DARK, pad=14, fontweight="bold")
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11, color="#333")
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11, color="#333")
    if grid_axis:
        ax.grid(axis=grid_axis, linestyle="--", alpha=0.4)


def save(fig, filename):
    fig.savefig(OUT / filename)
    plt.close(fig)
    print(f"[√] {filename}")


# ============================================================
# 图1: 各车间工序数量（含 C3-C5 重复展开后对比）
# ============================================================
def fig01_workshop_process_count():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ws = ["A", "B", "C", "D", "E"]
    base = [sum(1 for p in processes_raw if p[0] == w) for w in ws]
    expanded = base.copy()
    expanded[2] = 2 + 3 * 3  # C: C1, C2 + (C3-C5)*3
    x = np.arange(len(ws))
    bw = 0.38
    ax.bar(x - bw / 2, base, bw, color=C_PALER, edgecolor=C_DARK, label="原始工序数")
    ax.bar(x + bw / 2, expanded, bw, color=C_DARK, label="展开后（C3-C5 重复 3 次）")
    for i, (b, e) in enumerate(zip(base, expanded)):
        ax.text(i - bw / 2, b + 0.15, str(b), ha="center", color=C_DARK)
        ax.text(
            i + bw / 2, e + 0.15, str(e), ha="center", color=C_DARK, fontweight="bold"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(ws, fontsize=12)
    style_ax(ax, "各车间工序数量", "车间", "工序数")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "01_车间工序数量.png")


# ============================================================
# 图2: 各车间总工程量
# ============================================================
def fig02_workshop_total_volume():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ws = ["A", "B", "C", "D", "E"]
    # 原始（未展开）
    base = [sum(p[4] for p in processes_raw if p[0] == w) for w in ws]
    # 展开后（C3-C5 ×3）
    expanded = []
    for w in ws:
        if w == "C":
            v = sum(p[4] for p in processes_raw if p[0] == "C" and p[1] in ("C1", "C2"))
            v += (
                sum(
                    p[4]
                    for p in processes_raw
                    if p[0] == "C" and p[1] in ("C3", "C4", "C5")
                )
                * 3
            )
            expanded.append(v)
        else:
            expanded.append(sum(p[4] for p in processes_raw if p[0] == w))
    x = np.arange(len(ws))
    bw = 0.38
    ax.bar(x - bw / 2, base, bw, color=C_PALER, edgecolor=C_DARK, label="原始工程量")
    ax.bar(x + bw / 2, expanded, bw, color=C_DARK, label="展开后（C3-C5 ×3）")
    for i, (b, e) in enumerate(zip(base, expanded)):
        ax.text(i - bw / 2, b + 60, f"{b}", ha="center", color=C_DARK, fontsize=10)
        ax.text(
            i + bw / 2,
            e + 60,
            f"{e}",
            ha="center",
            color=C_DARK,
            fontsize=10,
            fontweight="bold",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(ws, fontsize=12)
    style_ax(ax, "各车间总工程量", "车间", "工程量 (m³)")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "02_车间总工程量.png")


# ============================================================
# 图3: 各类设备总工程量需求（瓶颈识别图）
# 每道工序对应类型的工程量都计入；C3-C5 ×3 已展开
# ============================================================
def fig03_equipment_total_demand():
    fig, ax = plt.subplots(figsize=(10, 5.8))
    demand = {k: 0 for k in PALETTE_EQ.keys()}
    for p in processes_raw:
        ws, pid, _, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for eq_name, _ in eqs:
            demand[eq_name] += vol * repeat
    # 排序
    items = sorted(demand.items(), key=lambda x: -x[1])
    names = [a for a, _ in items]
    vals = [b for _, b in items]
    colors = [PALETTE_EQ[n] for n in names]
    bars = ax.barh(names, vals, color=colors, edgecolor="white")
    for bar, v in zip(bars, vals):
        ax.text(
            v + max(vals) * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{int(v)} m³",
            va="center",
            color=C_DARK,
            fontsize=11,
            fontweight="bold",
        )
    ax.invert_yaxis()
    style_ax(
        ax,
        "各类设备累计工程量需求（已展开 C 车间）",
        "工程量 (m³)",
        "设备类型",
        grid_axis="x",
    )
    ax.set_xlim(0, max(vals) * 1.18)
    save(fig, "03_设备累计工程量需求.png")


# ============================================================
# 图4: 单设备承担时各工序所需时间（小时）—— 瓶颈分析
# 每行一道工序（已展开），左/右两段表示两类设备各自所需时间
# ============================================================
def fig04_process_durations():
    rows = []
    for p in processes_raw:
        ws, pid, name, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for r in range(repeat):
            label = f"{pid}" if repeat == 1 else f"{pid}#{r + 1}"
            row = {"label": label, "workshop": ws}
            for idx, (eq, eff) in enumerate(eqs):
                row[f"eq{idx}"] = eq
                row[f"t{idx}"] = vol / eff  # 小时
            rows.append(row)
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(11, max(7, 0.32 * len(df))))
    y = np.arange(len(df))[::-1]
    for i, row in df.iterrows():
        yi = y[i]
        # 第一类设备
        eq0 = row["eq0"]
        t0 = row["t0"]
        ax.barh(yi, t0, color=PALETTE_EQ[eq0], height=0.7, edgecolor="white")
        ax.text(
            t0 / 2,
            yi,
            f"{eq0}\n{t0:.2f}h",
            ha="center",
            va="center",
            color="white",
            fontsize=8,
            fontweight="bold",
        )
        # 第二类设备（若有）
        if "eq1" in row and isinstance(row["eq1"], str):
            eq1 = row["eq1"]
            t1 = row["t1"]
            ax.barh(
                yi,
                t1,
                left=t0 + 0.3,
                color=PALETTE_EQ[eq1],
                height=0.7,
                edgecolor="white",
            )
            ax.text(
                t0 + 0.3 + t1 / 2,
                yi,
                f"{eq1}\n{t1:.2f}h",
                ha="center",
                va="center",
                color="white",
                fontsize=8,
                fontweight="bold",
            )
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.workshop}-{r.label}" for r in df.itertuples()], fontsize=9)
    style_ax(
        ax,
        "单台设备完成各工序所需时间（小时，并列示意，非时序）",
        "小时",
        "工序",
        grid_axis="x",
    )
    save(fig, "04_单设备工序耗时.png")


# ============================================================
# 图5: 距离矩阵热力图（含班组与车间）
# ============================================================
def fig05_distance_heatmap():
    fig, ax = plt.subplots(figsize=(8, 6.5))
    mat = dist_mat.copy()
    mat_disp = mat.copy()
    mat_disp[mat == 0] = np.nan  # 自身距离不显示

    cmap = plt.get_cmap("Blues")
    im = ax.imshow(mat_disp, cmap=cmap, aspect="auto")

    ax.set_xticks(range(len(nodes)))
    ax.set_yticks(range(len(nodes)))
    ax.set_xticklabels(nodes, fontsize=11)
    ax.set_yticklabels(nodes, fontsize=11)

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", color="#888", fontsize=10)
            else:
                v = int(mat[i, j])
                color = "white" if v > mat.max() * 0.55 else C_DARK
                ax.text(
                    j,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    color=color,
                    fontsize=9,
                    fontweight="bold",
                )

    cb = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cb.set_label("距离 (m)", color="#333")
    ax.set_title(
        "班组与车间间距离矩阵", fontsize=14, color=C_DARK, pad=14, fontweight="bold"
    )
    ax.tick_params(colors="#444")
    save(fig, "05_距离矩阵热力图.png")


# ============================================================
# 图6: 班组设备配置对比
# ============================================================
def fig06_team_equipment_config():
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    eqs = equipment_config["设备"].tolist()
    t1 = equipment_config["班组1"].tolist()
    t2 = equipment_config["班组2"].tolist()
    x = np.arange(len(eqs))
    bw = 0.38
    ax.bar(x - bw / 2, t1, bw, color=C_DARK, label="班组1")
    ax.bar(x + bw / 2, t2, bw, color=C_ACCENT, label="班组2")
    for i, (a, b) in enumerate(zip(t1, t2)):
        ax.text(
            i - bw / 2, a + 0.08, str(a), ha="center", color=C_DARK, fontweight="bold"
        )
        ax.text(
            i + bw / 2, b + 0.08, str(b), ha="center", color=C_ACCENT, fontweight="bold"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    style_ax(ax, "两班组设备配置对比", "设备类型", "台数")
    ax.legend(frameon=False, loc="upper right")
    # 标注稀缺资源
    for i, eq in enumerate(eqs):
        if equipment_config.iloc[i]["班组1"] == 1:
            ax.annotate(
                "稀缺！",
                xy=(i, 1),
                xytext=(i, 2.2),
                ha="center",
                color=C_RED,
                fontsize=10,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2),
            )
    save(fig, "06_班组设备配置.png")


# ============================================================
# 图7: 设备单价（用于问题 4 预算决策参考）
# ============================================================
def fig07_equipment_price():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    df = equipment_config.sort_values("单价", ascending=True)
    eqs = df["设备"].tolist()
    prices = df["单价"].tolist()
    colors = [PALETTE_EQ[e] for e in eqs]
    bars = ax.barh(eqs, prices, color=colors, edgecolor="white")
    for bar, v in zip(bars, prices):
        ax.text(
            v + max(prices) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{v:,} 元",
            va="center",
            color=C_DARK,
            fontweight="bold",
            fontsize=11,
        )
    style_ax(
        ax, "设备单价（500000 元预算参考）", "单价 (元)", "设备类型", grid_axis="x"
    )
    ax.set_xlim(0, max(prices) * 1.22)
    # 标 500000 预算线
    ax.axvline(500000, color=C_RED, linestyle="--", alpha=0.7, linewidth=1.2)
    ax.text(500000, len(eqs) - 0.4, " 预算上限 500000", color=C_RED, fontsize=10)
    save(fig, "07_设备单价.png")


# ============================================================
# 图8: 工序设备协同情况（单设备 vs 双设备协同）
# ============================================================
def fig08_dual_equipment_share():
    single = []
    dual = []
    for p in processes_raw:
        ws, pid, name, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for r in range(repeat):
            (single if len(eqs) == 1 else dual).append(pid)

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    counts = [len(single), len(dual)]
    labels = [f"单设备工序  ({len(single)} 道)", f"双设备协同工序  ({len(dual)} 道)"]
    colors = [C_PALER, C_DARK]
    bars = ax.bar(labels, counts, color=colors, width=0.5)
    for bar, v in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 0.3,
            str(v),
            ha="center",
            color=C_DARK,
            fontweight="bold",
            fontsize=14,
        )
    pct = dual.__len__() / (len(single) + len(dual)) * 100
    style_ax(
        ax,
        f"工序协同形式分布（双设备协同占 {pct:.1f}%）",
        None,
        "工序数（已展开 C 车间）",
    )
    ax.set_ylim(0, max(counts) * 1.2)
    save(fig, "08_工序协同形式.png")


# ============================================================
# 图9: 各车间工序流程图（节点 + 箭头表示先后关系）
# ============================================================
def fig09_workshop_process_flow():
    fig, ax = plt.subplots(figsize=(13, 8))
    ws_order = ["A", "B", "C", "D", "E"]
    # 把每个车间的展开工序排成一行
    rows = {}
    for w in ws_order:
        seq = []
        for p in processes_raw:
            if p[0] != w:
                continue
            pid = p[1]
            if w == "C" and pid in ("C3", "C4", "C5"):
                continue
            seq.append((pid, p[2], p[3], p[4]))
        # 插入 C3-C5 重复
        if w == "C":
            new_seq = [s for s in seq if s[0] in ("C1", "C2")]
            for r in range(3):
                for pid in ("C3", "C4", "C5"):
                    base = next(p for p in processes_raw if p[1] == pid)
                    label = f"{pid}#{r + 1}"
                    new_seq.append((label, base[2], base[3], base[4]))
            seq = new_seq
        rows[w] = seq

    max_len = max(len(s) for s in rows.values())
    box_w = 1.5
    box_h = 0.85
    x_gap = 0.45

    for ri, w in enumerate(ws_order):
        y = (len(ws_order) - ri - 1) * 1.55
        seq = rows[w]
        for ci, (pid, name, eqs, vol) in enumerate(seq):
            x = ci * (box_w + x_gap)
            # 颜色根据是否是双设备
            color = C_DARK if len(eqs) == 2 else C_PALER
            box = FancyBboxPatch(
                (x, y),
                box_w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=color,
                edgecolor=C_DARK,
                linewidth=1,
            )
            ax.add_patch(box)
            ax.text(
                x + box_w / 2,
                y + box_h * 0.62,
                pid,
                ha="center",
                va="center",
                fontsize=10,
                color="white",
                fontweight="bold",
            )
            ax.text(
                x + box_w / 2,
                y + box_h * 0.25,
                name,
                ha="center",
                va="center",
                fontsize=8,
                color="white",
            )
            # 箭头到下一道
            if ci < len(seq) - 1:
                arr = FancyArrowPatch(
                    (x + box_w, y + box_h / 2),
                    (x + box_w + x_gap, y + box_h / 2),
                    arrowstyle="->",
                    mutation_scale=14,
                    color=C_DARK,
                    linewidth=1.3,
                )
                ax.add_patch(arr)
        # 车间标签
        ax.text(
            -1.0,
            y + box_h / 2,
            f"{w} 车间",
            ha="center",
            va="center",
            fontsize=13,
            color=C_DARK,
            fontweight="bold",
        )

    ax.set_xlim(-1.6, max_len * (box_w + x_gap) + 0.4)
    ax.set_ylim(-0.6, len(ws_order) * 1.55)
    ax.axis("off")
    ax.set_title(
        "各车间工序流程（深蓝=双设备协同，浅蓝=单设备）",
        fontsize=14,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    # 图例
    legend_elems = [
        mpatches.Patch(color=C_DARK, label="双设备协同工序"),
        mpatches.Patch(color=C_PALER, label="单设备工序"),
    ]
    ax.legend(handles=legend_elems, loc="lower right", frameon=False)
    save(fig, "09_车间工序流程.png")


# ============================================================
# 图10: 设备 × 车间 工程量需求矩阵（热力图）
# 揭示哪些"设备-车间"组合工程量大 → 预排班参考
# ============================================================
def fig10_equipment_workshop_matrix():
    eq_list = list(PALETTE_EQ.keys())
    ws_list = ["A", "B", "C", "D", "E"]
    mat = np.zeros((len(eq_list), len(ws_list)))
    for p in processes_raw:
        ws, pid, _, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for eq_name, _ in eqs:
            i = eq_list.index(eq_name)
            j = ws_list.index(ws)
            mat[i, j] += vol * repeat

    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    im = ax.imshow(mat, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(ws_list)))
    ax.set_yticks(range(len(eq_list)))
    ax.set_xticklabels(ws_list, fontsize=12)
    ax.set_yticklabels(eq_list, fontsize=11)
    for i in range(len(eq_list)):
        for j in range(len(ws_list)):
            v = mat[i, j]
            if v == 0:
                ax.text(j, i, "·", ha="center", va="center", color="#bbb", fontsize=14)
            else:
                color = "white" if v > mat.max() * 0.55 else C_DARK
                ax.text(
                    j,
                    i,
                    f"{int(v)}",
                    ha="center",
                    va="center",
                    color=color,
                    fontsize=10,
                    fontweight="bold",
                )
    cb = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cb.set_label("工程量 (m³)", color="#333")
    ax.set_title(
        "设备 × 车间 工程量需求矩阵",
        fontsize=14,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    ax.set_xlabel("车间", fontsize=11)
    ax.tick_params(colors="#444")
    save(fig, "10_设备车间工程量矩阵.png")


# ============================================================
# 图11: 节点空间布局示意（车间 + 班组）—— 距离图（弹簧布局近似）
# 用 networkx 风格的简化节点-边图（只画距离最短的若干边避免杂乱）
# ============================================================
def fig11_distance_network():
    # 用一个简单的二维布局（手工放置，便于阅读）
    pos = {
        "班组1": (0.0, 1.5),
        "班组2": (0.0, -1.5),
        "A": (3.0, 2.0),
        "B": (3.0, -2.0),
        "C": (5.0, 1.0),
        "D": (6.5, -1.0),
        "E": (4.0, 0.0),
    }
    fig, ax = plt.subplots(figsize=(11, 7.5))

    # 边：所有距离对，线宽 ∝ 距离，颜色 ∝ 距离
    edges = list(dist_pairs.items())
    max_d = max(v for _, v in edges)

    for (a, b), d in edges:
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        # 线宽：距离越大越粗
        lw = 0.6 + (d / max_d) * 2.2
        # 颜色：距离越大越深红
        ratio = d / max_d
        color = (0.9 - 0.6 * ratio, 0.5 - 0.3 * ratio, 0.4 - 0.3 * ratio)
        ax.plot([x1, x2], [y1, y2], color=color, lw=lw, alpha=0.6, zorder=1)
        # 距离文字
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my,
            f"{d}",
            fontsize=8,
            color="#333",
            bbox=dict(
                boxstyle="round,pad=0.15",
                facecolor="white",
                edgecolor="none",
                alpha=0.85,
            ),
            zorder=2,
        )

    # 节点
    for n, (x, y) in pos.items():
        is_team = n.startswith("班组")
        c = C_ACCENT if is_team else C_DARK
        size = 0.36 if is_team else 0.32
        circle = plt.Circle((x, y), size, color=c, zorder=3)
        ax.add_patch(circle)
        ax.text(
            x,
            y,
            n,
            ha="center",
            va="center",
            color="white",
            fontsize=11,
            fontweight="bold",
            zorder=4,
        )

    ax.set_xlim(-1.6, 8.2)
    ax.set_ylim(-3.2, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        "班组—车间空间关系示意（边的粗细/颜色表示距离大小，单位 m）",
        fontsize=13,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    legend_elems = [
        mpatches.Patch(color=C_ACCENT, label="班组（设备出发地）"),
        mpatches.Patch(color=C_DARK, label="车间（任务地）"),
    ]
    ax.legend(handles=legend_elems, loc="lower left", frameon=False)
    save(fig, "11_班组车间网络示意.png")


# ============================================================
# 图12: C 车间 C3-C5 重复 3 次展开示意（特殊性强调）
# ============================================================
def fig12_c_workshop_repeat():
    fig, ax = plt.subplots(figsize=(13, 4.5))
    seq = [
        "C1",
        "C2",
        "C3#1",
        "C4#1",
        "C5#1",
        "C3#2",
        "C4#2",
        "C5#2",
        "C3#3",
        "C4#3",
        "C5#3",
    ]
    box_w = 1.0
    box_h = 0.8
    x_gap = 0.32
    y0 = 0
    for i, pid in enumerate(seq):
        x = i * (box_w + x_gap)
        is_repeat_block = pid.startswith(("C3", "C4", "C5"))
        # 三个循环用不同色调区分
        if "C3#1" <= pid <= "C5#1":
            c = C_LIGHT
        elif "C3#2" <= pid <= "C5#2":
            c = C_MID
        elif "C3#3" <= pid <= "C5#3":
            c = C_DARK
        else:
            c = C_PALER
        box = FancyBboxPatch(
            (x, y0),
            box_w,
            box_h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=c,
            edgecolor=C_DARK,
            linewidth=1,
        )
        ax.add_patch(box)
        ax.text(
            x + box_w / 2,
            y0 + box_h / 2,
            pid,
            ha="center",
            va="center",
            fontsize=11,
            color="white",
            fontweight="bold",
        )
        if i < len(seq) - 1:
            arr = FancyArrowPatch(
                (x + box_w, y0 + box_h / 2),
                (x + box_w + x_gap, y0 + box_h / 2),
                arrowstyle="->",
                mutation_scale=12,
                color=C_DARK,
                linewidth=1.2,
            )
            ax.add_patch(arr)

    # 三个循环范围标注
    cycle_ranges = [(2, 4, "第 1 轮"), (5, 7, "第 2 轮"), (8, 10, "第 3 轮")]
    for s, e, label in cycle_ranges:
        x_start = s * (box_w + x_gap)
        x_end = e * (box_w + x_gap) + box_w
        ax.plot([x_start, x_end], [y0 + box_h + 0.15] * 2, color=C_RED, lw=1.3)
        ax.plot(
            [x_start, x_start],
            [y0 + box_h + 0.05, y0 + box_h + 0.15],
            color=C_RED,
            lw=1.3,
        )
        ax.plot(
            [x_end, x_end], [y0 + box_h + 0.05, y0 + box_h + 0.15], color=C_RED, lw=1.3
        )
        ax.text(
            (x_start + x_end) / 2,
            y0 + box_h + 0.28,
            label,
            ha="center",
            va="bottom",
            color=C_RED,
            fontsize=11,
            fontweight="bold",
        )

    total_w = len(seq) * (box_w + x_gap)
    ax.set_xlim(-0.5, total_w + 0.5)
    ax.set_ylim(-0.4, y0 + box_h + 0.9)
    ax.axis("off")
    ax.set_title(
        "C 车间工序展开：C3-C5 共需重复 3 轮（共 11 道工序）",
        fontsize=13,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    save(fig, "12_C车间重复展开.png")


# ============================================================
# 图13: 关键路径下界估算（每车间串行最快完工时间）
# 假设每道工序仅有 1 台对应设备工作，取双设备协同时取 max
# 这给出一个非常宽松的"理论下界"作为求解参考
# ============================================================
def fig13_workshop_lower_bound():
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ws_order = ["A", "B", "C", "D", "E"]
    lower_bounds_h = []
    for w in ws_order:
        total = 0.0
        for p in processes_raw:
            if p[0] != w:
                continue
            pid, name, eqs, vol = p[1], p[2], p[3], p[4]
            repeat = 3 if (w == "C" and pid in ("C3", "C4", "C5")) else 1
            # 双设备取 max 时间作为该工序耗时（假设各类只 1 台、不并行分担）
            t_h = max(vol / eff for _, eff in eqs)
            total += t_h * repeat
        lower_bounds_h.append(total)

    bars = ax.bar(ws_order, lower_bounds_h, color=C_DARK, width=0.55)
    for bar, v in zip(bars, lower_bounds_h):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 0.4,
            f"{v:.2f} h\n({int(round(v * 3600))} s)",
            ha="center",
            color=C_DARK,
            fontsize=10,
            fontweight="bold",
        )
    style_ax(ax, "各车间最快完工下界（单设备串行 · 不计运输）", "车间", "时间 (h)")
    ax.set_ylim(0, max(lower_bounds_h) * 1.25)
    save(fig, "13_车间完工下界.png")


# ============================================================
# 主程序
# ============================================================
if __name__ == "__main__":
    print("开始生成可视化 ...")
    fig01_workshop_process_count()
    fig02_workshop_total_volume()
    fig03_equipment_total_demand()
    fig04_process_durations()
    fig05_distance_heatmap()
    fig06_team_equipment_config()
    fig07_equipment_price()
    fig08_dual_equipment_share()
    fig09_workshop_process_flow()
    fig10_equipment_workshop_matrix()
    fig11_distance_network()
    fig12_c_workshop_repeat()
    fig13_workshop_lower_bound()
    print(f"\n全部图片已保存到: {OUT.resolve()}")
=======
"""
2026 五一杯 B 题：多工序协同作业问题 —— 基础数据可视化
每张图独立保存为单独 PNG 文件（不使用子图）
"""

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ============================================================
# 全局样式（科研蓝白）
# ============================================================
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110
plt.rcParams["savefig.dpi"] = 220
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

C_DARK = "#1f4e79"
C_MID = "#2e75b6"
C_LIGHT = "#5b9bd5"
C_PALER = "#9dc3e6"
C_PALEST = "#deebf7"
C_ACCENT = "#c55a11"
C_RED = "#a5252b"
C_GREY = "#6f6f6f"

PALETTE_WS = {
    "A": "#1f4e79",
    "B": "#2e75b6",
    "C": "#5b9bd5",
    "D": "#9dc3e6",
    "E": "#bdd7ee",
}
PALETTE_EQ = {
    "自动化输送臂": "#1f4e79",
    "工业清洗机": "#2e75b6",
    "精密灌装机": "#5b9bd5",
    "自动传感多功能机": "#c55a11",
    "高速抛光机": "#a5252b",
}

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)


# ============================================================
# 数据
# ============================================================
# (车间, 工序号, 工序名, [(设备, 效率 m³/h), ...], 工程量 m³)
processes_raw = [
    ("A", "A1", "缺陷填补", [("精密灌装机", 200), ("自动化输送臂", 250)], 300),
    ("A", "A2", "表面整平", [("高速抛光机", 100), ("工业清洗机", 250)], 500),
    ("A", "A3", "强度检测", [("自动传感多功能机", 100)], 500),
    ("B", "B1", "表面清理", [("工业清洗机", 100)], 120),
    ("B", "B2", "垫层构筑", [("精密灌装机", 200), ("自动化输送臂", 300)], 1500),
    ("B", "B3", "表面密封", [("精密灌装机", 350)], 360),
    ("B", "B4", "表面整平", [("高速抛光机", 120), ("自动传感多功能机", 100)], 360),
    ("C", "C1", "旧涂层剥离", [("工业清洗机", 250), ("自动化输送臂", 250)], 720),
    ("C", "C2", "基底填充", [("精密灌装机", 350)], 720),
    ("C", "C3", "密封覆盖", [("精密灌装机", 200), ("自动化输送臂", 250)], 360),
    ("C", "C4", "表面研磨", [("高速抛光机", 120), ("工业清洗机", 100)], 400),
    ("C", "C5", "质量检测", [("自动传感多功能机", 100)], 400),
    ("D", "D1", "碎屑清理", [("工业清洗机", 250)], 600),
    ("D", "D2", "基底固化", [("精密灌装机", 200), ("自动化输送臂", 300)], 800),
    ("D", "D3", "表面密封", [("精密灌装机", 350)], 450),
    ("D", "D4", "表面整平", [("高速抛光机", 120), ("自动传感多功能机", 300)], 1500),
    ("D", "D5", "承载检测", [("自动传感多功能机", 300)], 1500),
    ("D", "D6", "边缘修整", [("高速抛光机", 100)], 700),
    ("E", "E1", "基础处理", [("工业清洗机", 250)], 1000),
    ("E", "E2", "表面密封", [("精密灌装机", 350)], 600),
    ("E", "E3", "稳定性检测", [("自动传感多功能机", 300), ("工业清洗机", 100)], 600),
]

# 班组配置
equipment_config = pd.DataFrame(
    [
        {"设备": "自动化输送臂", "班组1": 4, "班组2": 4, "移动速度": 2, "单价": 50000},
        {"设备": "工业清洗机", "班组1": 5, "班组2": 5, "移动速度": 2, "单价": 40000},
        {"设备": "精密灌装机", "班组1": 5, "班组2": 5, "移动速度": 2, "单价": 35000},
        {
            "设备": "自动传感多功能机",
            "班组1": 1,
            "班组2": 1,
            "移动速度": 2,
            "单价": 80000,
        },
        {"设备": "高速抛光机", "班组1": 1, "班组2": 1, "移动速度": 2, "单价": 75000},
    ]
)

# 距离表（无向图）
nodes = ["班组1", "班组2", "A", "B", "C", "D", "E"]
dist_pairs = {
    ("班组1", "A"): 400,
    ("班组1", "B"): 620,
    ("班组1", "C"): 460,
    ("班组1", "D"): 710,
    ("班组1", "E"): 400,
    ("班组2", "A"): 500,
    ("班组2", "B"): 460,
    ("班组2", "C"): 620,
    ("班组2", "D"): 680,
    ("班组2", "E"): 550,
    ("A", "B"): 1020,
    ("A", "C"): 1050,
    ("A", "D"): 900,
    ("A", "E"): 1400,
    ("B", "C"): 1100,
    ("B", "D"): 1630,
    ("B", "E"): 720,
    ("C", "D"): 520,
    ("C", "E"): 850,
    ("D", "E"): 1030,
}

dist_mat = np.zeros((len(nodes), len(nodes)))
for i, a in enumerate(nodes):
    for j, b in enumerate(nodes):
        if a == b:
            continue
        if (a, b) in dist_pairs:
            dist_mat[i, j] = dist_pairs[(a, b)]
        elif (b, a) in dist_pairs:
            dist_mat[i, j] = dist_pairs[(b, a)]


# ============================================================
# 公共样式工具
# ============================================================
def style_ax(ax, title=None, xlabel=None, ylabel=None, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#444")
    ax.spines["bottom"].set_color("#444")
    ax.tick_params(colors="#444")
    if title:
        ax.set_title(title, fontsize=14, color=C_DARK, pad=14, fontweight="bold")
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11, color="#333")
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11, color="#333")
    if grid_axis:
        ax.grid(axis=grid_axis, linestyle="--", alpha=0.4)


def save(fig, filename):
    fig.savefig(OUT / filename)
    plt.close(fig)
    print(f"[√] {filename}")


# ============================================================
# 图1: 各车间工序数量（含 C3-C5 重复展开后对比）
# ============================================================
def fig01_workshop_process_count():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ws = ["A", "B", "C", "D", "E"]
    base = [sum(1 for p in processes_raw if p[0] == w) for w in ws]
    expanded = base.copy()
    expanded[2] = 2 + 3 * 3  # C: C1, C2 + (C3-C5)*3
    x = np.arange(len(ws))
    bw = 0.38
    ax.bar(x - bw / 2, base, bw, color=C_PALER, edgecolor=C_DARK, label="原始工序数")
    ax.bar(x + bw / 2, expanded, bw, color=C_DARK, label="展开后（C3-C5 重复 3 次）")
    for i, (b, e) in enumerate(zip(base, expanded)):
        ax.text(i - bw / 2, b + 0.15, str(b), ha="center", color=C_DARK)
        ax.text(
            i + bw / 2, e + 0.15, str(e), ha="center", color=C_DARK, fontweight="bold"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(ws, fontsize=12)
    style_ax(ax, "各车间工序数量", "车间", "工序数")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "01_车间工序数量.png")


# ============================================================
# 图2: 各车间总工程量
# ============================================================
def fig02_workshop_total_volume():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ws = ["A", "B", "C", "D", "E"]
    # 原始（未展开）
    base = [sum(p[4] for p in processes_raw if p[0] == w) for w in ws]
    # 展开后（C3-C5 ×3）
    expanded = []
    for w in ws:
        if w == "C":
            v = sum(p[4] for p in processes_raw if p[0] == "C" and p[1] in ("C1", "C2"))
            v += (
                sum(
                    p[4]
                    for p in processes_raw
                    if p[0] == "C" and p[1] in ("C3", "C4", "C5")
                )
                * 3
            )
            expanded.append(v)
        else:
            expanded.append(sum(p[4] for p in processes_raw if p[0] == w))
    x = np.arange(len(ws))
    bw = 0.38
    ax.bar(x - bw / 2, base, bw, color=C_PALER, edgecolor=C_DARK, label="原始工程量")
    ax.bar(x + bw / 2, expanded, bw, color=C_DARK, label="展开后（C3-C5 ×3）")
    for i, (b, e) in enumerate(zip(base, expanded)):
        ax.text(i - bw / 2, b + 60, f"{b}", ha="center", color=C_DARK, fontsize=10)
        ax.text(
            i + bw / 2,
            e + 60,
            f"{e}",
            ha="center",
            color=C_DARK,
            fontsize=10,
            fontweight="bold",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(ws, fontsize=12)
    style_ax(ax, "各车间总工程量", "车间", "工程量 (m³)")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "02_车间总工程量.png")


# ============================================================
# 图3: 各类设备总工程量需求（瓶颈识别图）
# 每道工序对应类型的工程量都计入；C3-C5 ×3 已展开
# ============================================================
def fig03_equipment_total_demand():
    fig, ax = plt.subplots(figsize=(10, 5.8))
    demand = {k: 0 for k in PALETTE_EQ.keys()}
    for p in processes_raw:
        ws, pid, _, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for eq_name, _ in eqs:
            demand[eq_name] += vol * repeat
    # 排序
    items = sorted(demand.items(), key=lambda x: -x[1])
    names = [a for a, _ in items]
    vals = [b for _, b in items]
    colors = [PALETTE_EQ[n] for n in names]
    bars = ax.barh(names, vals, color=colors, edgecolor="white")
    for bar, v in zip(bars, vals):
        ax.text(
            v + max(vals) * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{int(v)} m³",
            va="center",
            color=C_DARK,
            fontsize=11,
            fontweight="bold",
        )
    ax.invert_yaxis()
    style_ax(
        ax,
        "各类设备累计工程量需求（已展开 C 车间）",
        "工程量 (m³)",
        "设备类型",
        grid_axis="x",
    )
    ax.set_xlim(0, max(vals) * 1.18)
    save(fig, "03_设备累计工程量需求.png")


# ============================================================
# 图4: 单设备承担时各工序所需时间（小时）—— 瓶颈分析
# 每行一道工序（已展开），左/右两段表示两类设备各自所需时间
# ============================================================
def fig04_process_durations():
    rows = []
    for p in processes_raw:
        ws, pid, name, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for r in range(repeat):
            label = f"{pid}" if repeat == 1 else f"{pid}#{r + 1}"
            row = {"label": label, "workshop": ws}
            for idx, (eq, eff) in enumerate(eqs):
                row[f"eq{idx}"] = eq
                row[f"t{idx}"] = vol / eff  # 小时
            rows.append(row)
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(11, max(7, 0.32 * len(df))))
    y = np.arange(len(df))[::-1]
    for i, row in df.iterrows():
        yi = y[i]
        # 第一类设备
        eq0 = row["eq0"]
        t0 = row["t0"]
        ax.barh(yi, t0, color=PALETTE_EQ[eq0], height=0.7, edgecolor="white")
        ax.text(
            t0 / 2,
            yi,
            f"{eq0}\n{t0:.2f}h",
            ha="center",
            va="center",
            color="white",
            fontsize=8,
            fontweight="bold",
        )
        # 第二类设备（若有）
        if "eq1" in row and isinstance(row["eq1"], str):
            eq1 = row["eq1"]
            t1 = row["t1"]
            ax.barh(
                yi,
                t1,
                left=t0 + 0.3,
                color=PALETTE_EQ[eq1],
                height=0.7,
                edgecolor="white",
            )
            ax.text(
                t0 + 0.3 + t1 / 2,
                yi,
                f"{eq1}\n{t1:.2f}h",
                ha="center",
                va="center",
                color="white",
                fontsize=8,
                fontweight="bold",
            )
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.workshop}-{r.label}" for r in df.itertuples()], fontsize=9)
    style_ax(
        ax,
        "单台设备完成各工序所需时间（小时，并列示意，非时序）",
        "小时",
        "工序",
        grid_axis="x",
    )
    save(fig, "04_单设备工序耗时.png")


# ============================================================
# 图5: 距离矩阵热力图（含班组与车间）
# ============================================================
def fig05_distance_heatmap():
    fig, ax = plt.subplots(figsize=(8, 6.5))
    mat = dist_mat.copy()
    mat_disp = mat.copy()
    mat_disp[mat == 0] = np.nan  # 自身距离不显示

    cmap = plt.get_cmap("Blues")
    im = ax.imshow(mat_disp, cmap=cmap, aspect="auto")

    ax.set_xticks(range(len(nodes)))
    ax.set_yticks(range(len(nodes)))
    ax.set_xticklabels(nodes, fontsize=11)
    ax.set_yticklabels(nodes, fontsize=11)

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", color="#888", fontsize=10)
            else:
                v = int(mat[i, j])
                color = "white" if v > mat.max() * 0.55 else C_DARK
                ax.text(
                    j,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    color=color,
                    fontsize=9,
                    fontweight="bold",
                )

    cb = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cb.set_label("距离 (m)", color="#333")
    ax.set_title(
        "班组与车间间距离矩阵", fontsize=14, color=C_DARK, pad=14, fontweight="bold"
    )
    ax.tick_params(colors="#444")
    save(fig, "05_距离矩阵热力图.png")


# ============================================================
# 图6: 班组设备配置对比
# ============================================================
def fig06_team_equipment_config():
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    eqs = equipment_config["设备"].tolist()
    t1 = equipment_config["班组1"].tolist()
    t2 = equipment_config["班组2"].tolist()
    x = np.arange(len(eqs))
    bw = 0.38
    ax.bar(x - bw / 2, t1, bw, color=C_DARK, label="班组1")
    ax.bar(x + bw / 2, t2, bw, color=C_ACCENT, label="班组2")
    for i, (a, b) in enumerate(zip(t1, t2)):
        ax.text(
            i - bw / 2, a + 0.08, str(a), ha="center", color=C_DARK, fontweight="bold"
        )
        ax.text(
            i + bw / 2, b + 0.08, str(b), ha="center", color=C_ACCENT, fontweight="bold"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    style_ax(ax, "两班组设备配置对比", "设备类型", "台数")
    ax.legend(frameon=False, loc="upper right")
    # 标注稀缺资源
    for i, eq in enumerate(eqs):
        if equipment_config.iloc[i]["班组1"] == 1:
            ax.annotate(
                "稀缺！",
                xy=(i, 1),
                xytext=(i, 2.2),
                ha="center",
                color=C_RED,
                fontsize=10,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2),
            )
    save(fig, "06_班组设备配置.png")


# ============================================================
# 图7: 设备单价（用于问题 4 预算决策参考）
# ============================================================
def fig07_equipment_price():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    df = equipment_config.sort_values("单价", ascending=True)
    eqs = df["设备"].tolist()
    prices = df["单价"].tolist()
    colors = [PALETTE_EQ[e] for e in eqs]
    bars = ax.barh(eqs, prices, color=colors, edgecolor="white")
    for bar, v in zip(bars, prices):
        ax.text(
            v + max(prices) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{v:,} 元",
            va="center",
            color=C_DARK,
            fontweight="bold",
            fontsize=11,
        )
    style_ax(
        ax, "设备单价（500000 元预算参考）", "单价 (元)", "设备类型", grid_axis="x"
    )
    ax.set_xlim(0, max(prices) * 1.22)
    # 标 500000 预算线
    ax.axvline(500000, color=C_RED, linestyle="--", alpha=0.7, linewidth=1.2)
    ax.text(500000, len(eqs) - 0.4, " 预算上限 500000", color=C_RED, fontsize=10)
    save(fig, "07_设备单价.png")


# ============================================================
# 图8: 工序设备协同情况（单设备 vs 双设备协同）
# ============================================================
def fig08_dual_equipment_share():
    single = []
    dual = []
    for p in processes_raw:
        ws, pid, name, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for r in range(repeat):
            (single if len(eqs) == 1 else dual).append(pid)

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    counts = [len(single), len(dual)]
    labels = [f"单设备工序  ({len(single)} 道)", f"双设备协同工序  ({len(dual)} 道)"]
    colors = [C_PALER, C_DARK]
    bars = ax.bar(labels, counts, color=colors, width=0.5)
    for bar, v in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 0.3,
            str(v),
            ha="center",
            color=C_DARK,
            fontweight="bold",
            fontsize=14,
        )
    pct = dual.__len__() / (len(single) + len(dual)) * 100
    style_ax(
        ax,
        f"工序协同形式分布（双设备协同占 {pct:.1f}%）",
        None,
        "工序数（已展开 C 车间）",
    )
    ax.set_ylim(0, max(counts) * 1.2)
    save(fig, "08_工序协同形式.png")


# ============================================================
# 图9: 各车间工序流程图（节点 + 箭头表示先后关系）
# ============================================================
def fig09_workshop_process_flow():
    fig, ax = plt.subplots(figsize=(13, 8))
    ws_order = ["A", "B", "C", "D", "E"]
    # 把每个车间的展开工序排成一行
    rows = {}
    for w in ws_order:
        seq = []
        for p in processes_raw:
            if p[0] != w:
                continue
            pid = p[1]
            if w == "C" and pid in ("C3", "C4", "C5"):
                continue
            seq.append((pid, p[2], p[3], p[4]))
        # 插入 C3-C5 重复
        if w == "C":
            new_seq = [s for s in seq if s[0] in ("C1", "C2")]
            for r in range(3):
                for pid in ("C3", "C4", "C5"):
                    base = next(p for p in processes_raw if p[1] == pid)
                    label = f"{pid}#{r + 1}"
                    new_seq.append((label, base[2], base[3], base[4]))
            seq = new_seq
        rows[w] = seq

    max_len = max(len(s) for s in rows.values())
    box_w = 1.5
    box_h = 0.85
    x_gap = 0.45

    for ri, w in enumerate(ws_order):
        y = (len(ws_order) - ri - 1) * 1.55
        seq = rows[w]
        for ci, (pid, name, eqs, vol) in enumerate(seq):
            x = ci * (box_w + x_gap)
            # 颜色根据是否是双设备
            color = C_DARK if len(eqs) == 2 else C_PALER
            box = FancyBboxPatch(
                (x, y),
                box_w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=color,
                edgecolor=C_DARK,
                linewidth=1,
            )
            ax.add_patch(box)
            ax.text(
                x + box_w / 2,
                y + box_h * 0.62,
                pid,
                ha="center",
                va="center",
                fontsize=10,
                color="white",
                fontweight="bold",
            )
            ax.text(
                x + box_w / 2,
                y + box_h * 0.25,
                name,
                ha="center",
                va="center",
                fontsize=8,
                color="white",
            )
            # 箭头到下一道
            if ci < len(seq) - 1:
                arr = FancyArrowPatch(
                    (x + box_w, y + box_h / 2),
                    (x + box_w + x_gap, y + box_h / 2),
                    arrowstyle="->",
                    mutation_scale=14,
                    color=C_DARK,
                    linewidth=1.3,
                )
                ax.add_patch(arr)
        # 车间标签
        ax.text(
            -1.0,
            y + box_h / 2,
            f"{w} 车间",
            ha="center",
            va="center",
            fontsize=13,
            color=C_DARK,
            fontweight="bold",
        )

    ax.set_xlim(-1.6, max_len * (box_w + x_gap) + 0.4)
    ax.set_ylim(-0.6, len(ws_order) * 1.55)
    ax.axis("off")
    ax.set_title(
        "各车间工序流程（深蓝=双设备协同，浅蓝=单设备）",
        fontsize=14,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    # 图例
    legend_elems = [
        mpatches.Patch(color=C_DARK, label="双设备协同工序"),
        mpatches.Patch(color=C_PALER, label="单设备工序"),
    ]
    ax.legend(handles=legend_elems, loc="lower right", frameon=False)
    save(fig, "09_车间工序流程.png")


# ============================================================
# 图10: 设备 × 车间 工程量需求矩阵（热力图）
# 揭示哪些"设备-车间"组合工程量大 → 预排班参考
# ============================================================
def fig10_equipment_workshop_matrix():
    eq_list = list(PALETTE_EQ.keys())
    ws_list = ["A", "B", "C", "D", "E"]
    mat = np.zeros((len(eq_list), len(ws_list)))
    for p in processes_raw:
        ws, pid, _, eqs, vol = p
        repeat = 3 if (ws == "C" and pid in ("C3", "C4", "C5")) else 1
        for eq_name, _ in eqs:
            i = eq_list.index(eq_name)
            j = ws_list.index(ws)
            mat[i, j] += vol * repeat

    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    im = ax.imshow(mat, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(ws_list)))
    ax.set_yticks(range(len(eq_list)))
    ax.set_xticklabels(ws_list, fontsize=12)
    ax.set_yticklabels(eq_list, fontsize=11)
    for i in range(len(eq_list)):
        for j in range(len(ws_list)):
            v = mat[i, j]
            if v == 0:
                ax.text(j, i, "·", ha="center", va="center", color="#bbb", fontsize=14)
            else:
                color = "white" if v > mat.max() * 0.55 else C_DARK
                ax.text(
                    j,
                    i,
                    f"{int(v)}",
                    ha="center",
                    va="center",
                    color=color,
                    fontsize=10,
                    fontweight="bold",
                )
    cb = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cb.set_label("工程量 (m³)", color="#333")
    ax.set_title(
        "设备 × 车间 工程量需求矩阵",
        fontsize=14,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    ax.set_xlabel("车间", fontsize=11)
    ax.tick_params(colors="#444")
    save(fig, "10_设备车间工程量矩阵.png")


# ============================================================
# 图11: 节点空间布局示意（车间 + 班组）—— 距离图（弹簧布局近似）
# 用 networkx 风格的简化节点-边图（只画距离最短的若干边避免杂乱）
# ============================================================
def fig11_distance_network():
    # 用一个简单的二维布局（手工放置，便于阅读）
    pos = {
        "班组1": (0.0, 1.5),
        "班组2": (0.0, -1.5),
        "A": (3.0, 2.0),
        "B": (3.0, -2.0),
        "C": (5.0, 1.0),
        "D": (6.5, -1.0),
        "E": (4.0, 0.0),
    }
    fig, ax = plt.subplots(figsize=(11, 7.5))

    # 边：所有距离对，线宽 ∝ 距离，颜色 ∝ 距离
    edges = list(dist_pairs.items())
    max_d = max(v for _, v in edges)

    for (a, b), d in edges:
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        # 线宽：距离越大越粗
        lw = 0.6 + (d / max_d) * 2.2
        # 颜色：距离越大越深红
        ratio = d / max_d
        color = (0.9 - 0.6 * ratio, 0.5 - 0.3 * ratio, 0.4 - 0.3 * ratio)
        ax.plot([x1, x2], [y1, y2], color=color, lw=lw, alpha=0.6, zorder=1)
        # 距离文字
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my,
            f"{d}",
            fontsize=8,
            color="#333",
            bbox=dict(
                boxstyle="round,pad=0.15",
                facecolor="white",
                edgecolor="none",
                alpha=0.85,
            ),
            zorder=2,
        )

    # 节点
    for n, (x, y) in pos.items():
        is_team = n.startswith("班组")
        c = C_ACCENT if is_team else C_DARK
        size = 0.36 if is_team else 0.32
        circle = plt.Circle((x, y), size, color=c, zorder=3)
        ax.add_patch(circle)
        ax.text(
            x,
            y,
            n,
            ha="center",
            va="center",
            color="white",
            fontsize=11,
            fontweight="bold",
            zorder=4,
        )

    ax.set_xlim(-1.6, 8.2)
    ax.set_ylim(-3.2, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        "班组—车间空间关系示意（边的粗细/颜色表示距离大小，单位 m）",
        fontsize=13,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    legend_elems = [
        mpatches.Patch(color=C_ACCENT, label="班组（设备出发地）"),
        mpatches.Patch(color=C_DARK, label="车间（任务地）"),
    ]
    ax.legend(handles=legend_elems, loc="lower left", frameon=False)
    save(fig, "11_班组车间网络示意.png")


# ============================================================
# 图12: C 车间 C3-C5 重复 3 次展开示意（特殊性强调）
# ============================================================
def fig12_c_workshop_repeat():
    fig, ax = plt.subplots(figsize=(13, 4.5))
    seq = [
        "C1",
        "C2",
        "C3#1",
        "C4#1",
        "C5#1",
        "C3#2",
        "C4#2",
        "C5#2",
        "C3#3",
        "C4#3",
        "C5#3",
    ]
    box_w = 1.0
    box_h = 0.8
    x_gap = 0.32
    y0 = 0
    for i, pid in enumerate(seq):
        x = i * (box_w + x_gap)
        is_repeat_block = pid.startswith(("C3", "C4", "C5"))
        # 三个循环用不同色调区分
        if "C3#1" <= pid <= "C5#1":
            c = C_LIGHT
        elif "C3#2" <= pid <= "C5#2":
            c = C_MID
        elif "C3#3" <= pid <= "C5#3":
            c = C_DARK
        else:
            c = C_PALER
        box = FancyBboxPatch(
            (x, y0),
            box_w,
            box_h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=c,
            edgecolor=C_DARK,
            linewidth=1,
        )
        ax.add_patch(box)
        ax.text(
            x + box_w / 2,
            y0 + box_h / 2,
            pid,
            ha="center",
            va="center",
            fontsize=11,
            color="white",
            fontweight="bold",
        )
        if i < len(seq) - 1:
            arr = FancyArrowPatch(
                (x + box_w, y0 + box_h / 2),
                (x + box_w + x_gap, y0 + box_h / 2),
                arrowstyle="->",
                mutation_scale=12,
                color=C_DARK,
                linewidth=1.2,
            )
            ax.add_patch(arr)

    # 三个循环范围标注
    cycle_ranges = [(2, 4, "第 1 轮"), (5, 7, "第 2 轮"), (8, 10, "第 3 轮")]
    for s, e, label in cycle_ranges:
        x_start = s * (box_w + x_gap)
        x_end = e * (box_w + x_gap) + box_w
        ax.plot([x_start, x_end], [y0 + box_h + 0.15] * 2, color=C_RED, lw=1.3)
        ax.plot(
            [x_start, x_start],
            [y0 + box_h + 0.05, y0 + box_h + 0.15],
            color=C_RED,
            lw=1.3,
        )
        ax.plot(
            [x_end, x_end], [y0 + box_h + 0.05, y0 + box_h + 0.15], color=C_RED, lw=1.3
        )
        ax.text(
            (x_start + x_end) / 2,
            y0 + box_h + 0.28,
            label,
            ha="center",
            va="bottom",
            color=C_RED,
            fontsize=11,
            fontweight="bold",
        )

    total_w = len(seq) * (box_w + x_gap)
    ax.set_xlim(-0.5, total_w + 0.5)
    ax.set_ylim(-0.4, y0 + box_h + 0.9)
    ax.axis("off")
    ax.set_title(
        "C 车间工序展开：C3-C5 共需重复 3 轮（共 11 道工序）",
        fontsize=13,
        color=C_DARK,
        pad=14,
        fontweight="bold",
    )
    save(fig, "12_C车间重复展开.png")


# ============================================================
# 图13: 关键路径下界估算（每车间串行最快完工时间）
# 假设每道工序仅有 1 台对应设备工作，取双设备协同时取 max
# 这给出一个非常宽松的"理论下界"作为求解参考
# ============================================================
def fig13_workshop_lower_bound():
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ws_order = ["A", "B", "C", "D", "E"]
    lower_bounds_h = []
    for w in ws_order:
        total = 0.0
        for p in processes_raw:
            if p[0] != w:
                continue
            pid, name, eqs, vol = p[1], p[2], p[3], p[4]
            repeat = 3 if (w == "C" and pid in ("C3", "C4", "C5")) else 1
            # 双设备取 max 时间作为该工序耗时（假设各类只 1 台、不并行分担）
            t_h = max(vol / eff for _, eff in eqs)
            total += t_h * repeat
        lower_bounds_h.append(total)

    bars = ax.bar(ws_order, lower_bounds_h, color=C_DARK, width=0.55)
    for bar, v in zip(bars, lower_bounds_h):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 0.4,
            f"{v:.2f} h\n({int(round(v * 3600))} s)",
            ha="center",
            color=C_DARK,
            fontsize=10,
            fontweight="bold",
        )
    style_ax(ax, "各车间最快完工下界（单设备串行 · 不计运输）", "车间", "时间 (h)")
    ax.set_ylim(0, max(lower_bounds_h) * 1.25)
    save(fig, "13_车间完工下界.png")


# ============================================================
# 主程序
# ============================================================
if __name__ == "__main__":
    print("开始生成可视化 ...")
    fig01_workshop_process_count()
    fig02_workshop_total_volume()
    fig03_equipment_total_demand()
    fig04_process_durations()
    fig05_distance_heatmap()
    fig06_team_equipment_config()
    fig07_equipment_price()
    fig08_dual_equipment_share()
    fig09_workshop_process_flow()
    fig10_equipment_workshop_matrix()
    fig11_distance_network()
    fig12_c_workshop_repeat()
    fig13_workshop_lower_bound()
    print(f"\n全部图片已保存到: {OUT.resolve()}")
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
