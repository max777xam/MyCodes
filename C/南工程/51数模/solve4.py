<<<<<<< HEAD
import math
import copy
from collections import defaultdict
from pathlib import Path
from tabulate import tabulate
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.dpi"] = 200
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

BUDGET = 500000

SPEED = 2

WS_COLOR = {
    "A": "#4A6B8A",
    "B": "#6E8B72",
    "C": "#C48A6E",
    "D": "#A0A8B0",
    "E": "#E0C8A0",
}

EQ_COLOR = {
    "自动化输送臂": "#2B5E6E",
    "工业清洗机": "#4F8A7A",
    "精密灌装机": "#8F7A5C",
    "自动传感多功能机": "#C4A27A",
    "高速抛光机": "#BFC2B2",
}

CREW_COLOR = {"1": "#2C6B4F", "2": "#E5956E"}

EQ_PRICES = {
    "自动化输送臂": 50000,
    "工业清洗机": 40000,
    "精密灌装机": 35000,
    "自动传感多功能机": 80000,
    "高速抛光机": 75000,
}

DEVICES_BASE = {
    "自动化输送臂": 4,
    "工业清洗机": 5,
    "精密灌装机": 5,
    "自动传感多功能机": 1,
    "高速抛光机": 1,
}

DIST_RAW = {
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

PROCESS_RAW = [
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

TYPE_ORDER = [
    "精密灌装机",
    "自动化输送臂",
    "工业清洗机",
    "高速抛光机",
    "自动传感多功能机",
]


def transport(a, b):
    if a == b:
        return 0
    if (a, b) in DIST_RAW:
        return math.ceil(DIST_RAW[(a, b)] / SPEED)
    if (b, a) in DIST_RAW:
        return math.ceil(DIST_RAW[(b, a)] / SPEED)
    return 10**9


def expand_processes():
    out = []
    for ws, pid, name, eqs, vol in PROCESS_RAW:
        if ws == "C" and pid == "C3":
            c_procs = [
                p for p in PROCESS_RAW if p[0] == "C" and p[1] in ("C3", "C4", "C5")
            ]
            for round in range(1, 4):
                for cp in c_procs:
                    out.append((cp[0], f"{cp[1]}#{round}", cp[2], cp[3], cp[4]))
        elif ws == "C" and pid in ("C4", "C5"):
            continue  
        else:
            out.append((ws, pid, name, eqs, vol))
    return out


def fmt_time(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h}:{m:02d}:{s:02d}"


class Scheduler:
    def __init__(self, teams=("1", "2"), priority="earliest_start", overrides=None):
        self.teams = teams
        self.priority = priority
        self.overrides = overrides or {}
        self.processes = expand_processes()
        self.proc_info = {p[1]: p for p in self.processes}
        self.ws_order = self._build_ws_order()
        self.devices = self._init_devices()
        self.proc_state = {p[1]: "pending" for p in self.processes}
        self.proc_start = {}
        self.proc_end = {}
        self.records = []
        self.proc_records = {}
    def _build_ws_order(self):
        order = {}
        for ws, pid, name, eqs, vol in self.processes:
            order.setdefault(ws, []).append(pid)
        return order
    def _init_devices(self):
        devs = {eq: [] for eq in DEVICES_BASE.keys()}
        for team in self.teams:
            for eq_type, base in DEVICES_BASE.items():
                extra = self.overrides.get(team, {}).get(eq_type, 0)
                total = base + extra
                for i in range(1, total + 1):
                    devs[eq_type].append(
                        {
                            "id": f"{eq_type}{team}-{i}",
                            "team": team,
                            "location": f"班组{team}",
                            "free_at": 0,
                        }
                    )
        return devs
    def _predecessor(self, pid):
        ws = self.proc_info[pid][0]
        seq = self.ws_order[ws]
        idx = seq.index(pid)
        return seq[idx - 1] if idx > 0 else None
    def _ready_set(self):
        ready = []
        for pid, st in self.proc_state.items():
            if st != "pending":
                continue
            pred = self._predecessor(pid)
            if pred is None or self.proc_state[pred] == "done":
                ready.append(pid)
        return ready
    def _compute_earliest(self, pid):
        ws, _, name, eqs, vol = self.proc_info[pid]
        pred = self._predecessor(pid)
        prev_end = self.proc_end[pred] if pred else 0
        type_plans = []
        for eq_type, eff in eqs:
            all_devs = self.devices[eq_type]
            n = len(all_devs)
            arrivals = [d["free_at"] + transport(d["location"], ws) for d in all_devs]
            arr_max = max(arrivals)
            t_start = max(prev_end, arr_max)
            t_dur = math.ceil(vol * 3600 / (n * eff))
            t_end = t_start + t_dur
            type_plans.append(
                {
                    "eq_type": eq_type,
                    "eff": eff,
                    "devs": list(all_devs),
                    "arrival_max": arr_max,
                    "start": t_start,
                    "dur": t_dur,
                    "end": t_end,
                }
            )
        return type_plans
    def _priority_score(self, pid, type_plans):
        start = min(t["start"] for t in type_plans)
        end = max(t["end"] for t in type_plans)
        proc_dur = max(t["dur"] for t in type_plans)
        if self.priority == "earliest_start":
            return (start, end)
        if self.priority == "earliest_end":
            return (end, start)
        if self.priority == "lpt":
            return (-proc_dur, start)
        if self.priority == "spt":
            return (proc_dur, start)
        return (start, end)
    def _execute(self, pid, type_plans):
        ws = self.proc_info[pid][0]
        proc_start = min(t["start"] for t in type_plans)
        proc_end = max(t["end"] for t in type_plans)
        for tp in type_plans:
            for d in tp["devs"]:
                self.records.append(
                    {
                        "设备编号": d["id"],
                        "设备类型": tp["eq_type"],
                        "班组": d["team"],
                        "车间": ws,
                        "起始时间(s)": tp["start"],
                        "结束时间(s)": tp["end"],
                        "持续工作时间(s)": tp["dur"],
                        "工序编号": pid,
                    }
                )
                d["location"] = ws
                d["free_at"] = tp["end"]
        self.proc_state[pid] = "done"
        self.proc_start[pid] = proc_start
        self.proc_end[pid] = proc_end
        self.proc_records[pid] = {
            "ws": ws,
            "start": proc_start,
            "end": proc_end,
        }
    def solve(self):
        while True:
            ready = self._ready_set()
            if not ready:
                break
            cands = []
            for pid in ready:
                tp = self._compute_earliest(pid)
                cands.append((self._priority_score(pid, tp), pid, tp))
            cands.sort(key=lambda x: x[0])
            _, pid, tp = cands[0]
            self._execute(pid, tp)
        makespan = max(self.proc_end.values()) if self.proc_end else 0
        return makespan, self.records


def evaluate(overrides):
    best = None
    for prio in ["earliest_start", "earliest_end", "lpt", "spt"]:
        sched = Scheduler(teams=("1", "2"), priority=prio, overrides=overrides)
        ms, _ = sched.solve()
        if best is None or ms < best["ms"]:
            best = {"ms": ms, "sched": sched, "priority": prio}
    return best


def greedy_purchase(budget=BUDGET, verbose=True):
    overrides = {"1": {}, "2": {}}
    cost = 0
    base = evaluate(overrides)
    base_ms = base["ms"]
    history = [
        {
            "cost": 0,
            "ms": base_ms,
            "action": "(初始)",
            "overrides": copy.deepcopy(overrides),
        }
    ]
    if verbose:
        print(f"初始 (无增购)  → makespan = {base_ms}s ({fmt_time(base_ms)})")
    iter_no = 0
    while True:
        iter_no += 1
        candidates = []
        for team in ("1", "2"):
            for eq, price in EQ_PRICES.items():
                if cost + price > budget:
                    continue
                trial = {t: dict(d) for t, d in overrides.items()}
                trial[team][eq] = trial[team].get(eq, 0) + 1
                trial_best = evaluate(trial)
                candidates.append(
                    {
                        "team": team,
                        "eq": eq,
                        "price": price,
                        "ms": trial_best["ms"],
                        "overrides": trial,
                    }
                )
        if not candidates:
            if verbose:
                print(f"剩余预算不足以购买任何设备，结束。")
            break
        candidates.sort(key=lambda x: x["ms"])
        best_step = candidates[0]
        if best_step["ms"] >= base_ms:
            if verbose:
                print(
                    f"轮 {iter_no}: 没有改进动作（最佳尝试 makespan={best_step["ms"]}s "
                    f"≥ 当前 {base_ms}s），结束。"
                )
            break
        improvement = base_ms - best_step["ms"]
        overrides = best_step["overrides"]
        cost += best_step["price"]
        base_ms = best_step["ms"]
        action = (
            f"+1 {best_step["eq"]} → 班组{best_step["team"]} (花 {best_step["price"]})"
        )
        history.append(
            {
                "cost": cost,
                "ms": base_ms,
                "action": action,
                "overrides": copy.deepcopy(overrides),
            }
        )
        if verbose:
            print(
                f"轮 {iter_no}: {action}  累计 {cost} 元  "
                f"→ makespan {base_ms}s (-{improvement}s)"
            )
    return overrides, cost, base_ms, history


def build_table4(records):
    df = pd.DataFrame(records)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (i, row["班组"], row["设备编号"], row["起始时间(s)"])
        return (99, row["班组"], row["设备编号"], row["起始时间(s)"])
    df["_k"] = df.apply(sort_key, axis=1)
    df = df.sort_values("_k").drop(columns="_k").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df.insert(0, "序号", range(1, len(df) + 1))
    return df[
        [
            "序号",
            "设备编号",
            "起始时间",
            "结束时间",
            "持续工作时间(s)",
            "工序编号",
            "班组",
        ]
    ]


def build_table5(overrides, cost):
    rows = []
    for eq in TYPE_ORDER:
        n1 = overrides.get("1", {}).get(eq, 0)
        n2 = overrides.get("2", {}).get(eq, 0)
        rows.append({"设备名称": eq, "班组1购买台数": n1, "班组2购买台数": n2})
    df = pd.DataFrame(rows)
    return df


def viz1_gantt_with_purchase(records, makespan, overrides, out_path):
    devs = sorted(
        {r["设备编号"] for r in records},
        key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d),
    )
    dev_idx = {d: i for i, d in enumerate(devs)}
    purchased = set()
    for team, plan in overrides.items():
        for eq, n in plan.items():
            base = DEVICES_BASE[eq]
            for i in range(base + 1, base + n + 1):
                purchased.add(f"{eq}{team}-{i}")
    fig, ax = plt.subplots(figsize=(15, max(8, 0.32 * len(devs))))
    for r in records:
        i = dev_idx[r["设备编号"]]
        ws = r["车间"]
        is_new = r["设备编号"] in purchased
        ax.barh(
            i,
            r["持续工作时间(s)"],
            left=r["起始时间(s)"],
            color=WS_COLOR[ws],
            edgecolor="#a5252b" if is_new else "#c7c7c7",
            linewidth=1.5 if is_new else 0.5,
            height=0.7,
        )
        if r["持续工作时间(s)"] > makespan * 0.02:
            ax.text(
                r["起始时间(s)"] + r["持续工作时间(s)"] / 2,
                i,
                r["工序编号"],
                ha="center",
                va="center",
                color="#c7c7c7",
                fontsize=7,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=8)
    ax.invert_yaxis()
    for i, d in enumerate(devs):
        team = "1" if "1-" in d else "2"
        ax.get_yticklabels()[i].set_color(CREW_COLOR[team])
        if d in purchased:
            ax.get_yticklabels()[i].set_fontweight("bold")
            ax.get_yticklabels()[i].set_color("#a5252b")
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        f"问题 4 设备甘特图（红色外框为新购设备）  "
        f"makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    legend.append(
        mpatches.Patch(
            facecolor="none", edgecolor="#a5252b", linewidth=1.5, label="新购设备"
        )
    )
    ax.legend(handles=legend, loc="lower right", frameon=False, ncol=6)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz2_purchase_history(history, out_path):
    costs = [h["cost"] for h in history]
    mss = [h["ms"] for h in history]
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax1.plot(
        range(len(history)),
        mss,
        marker="o",
        color="#FF8C00",
        lw=2,
        markersize=8,
        label="makespan (s)",
    )
    for i, (c, m) in enumerate(zip(costs, mss)):
        if i == 0:
            ax1.annotate(
                "初始",
                (i, m),
                textcoords="offset points",
                xytext=(8, -2),
                fontsize=9,
                color="#000000",
            )
        else:
            improvement = mss[i - 1] - m
            ax1.annotate(
                f"-{improvement}s",
                (i, m),
                textcoords="offset points",
                xytext=(8, -2),
                fontsize=8,
                color="#000000",
            )
    ax1.set_xlabel("购置轮次")
    ax1.set_ylabel("makespan (s)", color="#000000")
    ax1.tick_params(axis="y", labelcolor="#000000")
    ax1.grid(linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax2 = ax1.twinx()
    ax2.plot(
        range(len(history)),
        costs,
        marker="s",
        color="#2E8B57",
        lw=1.6,
        markersize=6,
        alpha=0.8,
        label="累计花费 (元)",
    )
    ax2.set_ylabel("累计花费 (元)", color="#000000")
    ax2.tick_params(axis="y", labelcolor="#000000")
    ax2.axhline(BUDGET, color="#a5252b", linestyle="--", alpha=0.5, lw=1)
    ax2.text(
        len(history) - 1, BUDGET, " 预算上限", color="#a5252b", fontsize=9, ha="right"
    )
    ax2.spines["top"].set_visible(False)
    ax1.set_title(
        "问题 4 贪心增量购置过程：每轮 +1 设备的 makespan 改进",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    actions = [h["action"][:18] for h in history]
    ax1.set_xticks(range(len(history)))
    ax1.set_xticklabels(actions, rotation=30, ha="right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def viz3_purchase_plan(overrides, cost, out_path):
    """购置方案柱状图"""
    eqs = TYPE_ORDER
    t1 = [overrides.get("1", {}).get(e, 0) for e in eqs]
    t2 = [overrides.get("2", {}).get(e, 0) for e in eqs]
    cost_each = [(t1[i] + t2[i]) * EQ_PRICES[e] for i, e in enumerate(eqs)]
    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(eqs))
    bw = 0.38
    bars1 = ax.bar(x - bw / 2, t1, bw, color="#2C6B4F", label="班组 1")
    bars2 = ax.bar(x + bw / 2, t2, bw, color="#E5956E", label="班组 2")
    ymax = max(t1 + t2) if (t1 + t2) else 1
    for i, (a, b) in enumerate(zip(t1, t2)):
        if a > 0:
            ax.text(
                i - bw / 2,
                a + ymax * 0.04,
                str(a),
                ha="center",
                color="#2C6B4F",
                fontweight="bold",
            )
        if b > 0:
            ax.text(
                i + bw / 2,
                b + ymax * 0.04,
                str(b),
                ha="center",
                color="#E5956E",
                fontweight="bold",
            )
        if cost_each[i] > 0:
            ax.text(
                i,
                -ymax * 0.18,
                f"类型小计\n{cost_each[i]:,} 元",
                ha="center",
                fontsize=8,
                color="#000000",
            )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    ax.set_ylabel("购买台数")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(-ymax * 0.3, max(ymax * 1.35, 1.5))
    ax.set_title(
        f"问题 4 购置方案 \n 总花费 {cost:,} 元 / 预算 {BUDGET:,} 元 "
        f"(剩余 {BUDGET - cost:,} 元)",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(out_path)
    plt.close(fig)


def viz4_workshop_gantt(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    fig, ax = plt.subplots(figsize=(15, 5.5))
    for i, ws in enumerate(ws_list):
        procs = [(pid, info) for pid, info in proc_records.items() if info["ws"] == ws]
        procs.sort(key=lambda x: x[1]["start"])
        for pid, info in procs:
            dur = info["end"] - info["start"]
            ax.barh(
                i,
                dur,
                left=info["start"],
                color=WS_COLOR[ws],
                edgecolor="#c7c7c7",
                height=0.65,
            )
            if dur > makespan * 0.022:
                ax.text(
                    info["start"] + dur / 2,
                    i,
                    pid,
                    ha="center",
                    va="center",
                    color="#c7c7c7",
                    fontsize=8.5,
                    fontweight="bold",
                )
    ax.set_yticks(range(len(ws_list)))
    ax.set_yticklabels([f"{w} 车间" for w in ws_list], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        f"问题 4 车间甘特图  makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz5_team_balance(records, makespan, out_path):
    util_eq_team = defaultdict(int)
    util_team = defaultdict(int)
    for r in records:
        util_eq_team[(r["设备类型"], r["班组"])] += r["持续工作时间(s)"]
        util_team[r["班组"]] += r["持续工作时间(s)"]
    fig, ax = plt.subplots(figsize=(11, 6))
    eqs = TYPE_ORDER
    x = np.arange(len(eqs))
    bw = 0.38
    t1 = [util_eq_team[(e, "1")] for e in eqs]
    t2 = [util_eq_team[(e, "2")] for e in eqs]
    ax.bar(x - bw / 2, t1, bw, color="#2C6B4F", label="班组 1")
    ax.bar(x + bw / 2, t2, bw, color="#E5956E", label="班组 2")
    mx = max(t1 + t2) if (t1 + t2) else 0
    for i, (a, b) in enumerate(zip(t1, t2)):
        ax.text(
            i - bw / 2, a + mx * 0.01, f"{a}", ha="center", fontsize=9, color="#2C6B4F"
        )
        ax.text(
            i + bw / 2, b + mx * 0.01, f"{b}", ha="center", fontsize=9, color="#E5956E"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    ax.set_ylabel("累计工作时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_title(
        f"问题 4 班组工作量对比  "
        f"班组1合计 {util_team["1"]}s, 班组2合计 {util_team["2"]}s",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False)
    fig.savefig(out_path)
    plt.close(fig)


def main():
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    print("=" * 70)
    print(f"问题 4 求解：{BUDGET:,} 元预算购置 + 调度优化")
    print("=" * 70)
    print("\n【贪心增量搜索过程】")
    overrides, cost, makespan, history = greedy_purchase(budget=BUDGET, verbose=True)
    print("\n" + "=" * 70)
    print(f">>> 完成问题 4 任务的最短时长: {makespan}s = {fmt_time(makespan)} <<<")
    print(f">>> 购置总费用: {cost:,} 元 (剩余 {BUDGET - cost:,} 元) <<<")
    print("=" * 70)
    final_best = evaluate(overrides)
    sched = final_best["sched"]
    records = sched.records
    proc_records = sched.proc_records
    proc_rows = []
    for pid in sorted(
        proc_records, key=lambda p: (proc_records[p]["ws"], proc_records[p]["start"])
    ):
        info = proc_records[pid]
        dur = info["end"] - info["start"]
        proc_rows.append(
            [
                pid,
                info["ws"],
                fmt_time(info["start"]),
                fmt_time(info["end"]),
                dur,
            ]
        )
    print("\n工序级时间表:")
    print(
        tabulate(
            proc_rows,
            headers=["工序", "车间", "起始时间", "结束时间", "耗时(s)"],
            tablefmt="pretty",
            numalign="right",
            stralign="left",
        )
    )
    table4 = build_table4(records)
    table4.to_excel(out_dir / "problem4_table4.xlsx", index=False)
    table5 = build_table5(overrides, cost)
    table5.to_excel(out_dir / "problem4_table5.xlsx", index=False)
    print("\n表 5 内容:")
    print(
        tabulate(
            table5,
            headers=table5.columns,
            tablefmt="pretty",
            showindex=False,
            stralign="center",
            numalign="center",
        )
    )
    print(f"购置设备总费用: {cost:,} 元")
    viz1_gantt_with_purchase(
        records, makespan, overrides, out_dir / "problem4_01_gantt_with_purchase.png"
    )
    viz2_purchase_history(history, out_dir / "problem4_02_purchase_history.png")
    viz3_purchase_plan(overrides, cost, out_dir / "problem4_03_purchase_plan.png")
    viz4_workshop_gantt(
        proc_records, makespan, out_dir / "problem4_04_workshop_gantt.png"
    )
    viz5_team_balance(records, makespan, out_dir / "problem4_05_team_balance.png")


if __name__ == "__main__":
    main()
=======
import math
import copy
from collections import defaultdict
from pathlib import Path
from tabulate import tabulate
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.dpi"] = 200
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

BUDGET = 500000

SPEED = 2

WS_COLOR = {
    "A": "#4A6B8A",
    "B": "#6E8B72",
    "C": "#C48A6E",
    "D": "#A0A8B0",
    "E": "#E0C8A0",
}

EQ_COLOR = {
    "自动化输送臂": "#2B5E6E",
    "工业清洗机": "#4F8A7A",
    "精密灌装机": "#8F7A5C",
    "自动传感多功能机": "#C4A27A",
    "高速抛光机": "#BFC2B2",
}

CREW_COLOR = {"1": "#2C6B4F", "2": "#E5956E"}

EQ_PRICES = {
    "自动化输送臂": 50000,
    "工业清洗机": 40000,
    "精密灌装机": 35000,
    "自动传感多功能机": 80000,
    "高速抛光机": 75000,
}

DEVICES_BASE = {
    "自动化输送臂": 4,
    "工业清洗机": 5,
    "精密灌装机": 5,
    "自动传感多功能机": 1,
    "高速抛光机": 1,
}

DIST_RAW = {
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

PROCESS_RAW = [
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

TYPE_ORDER = [
    "精密灌装机",
    "自动化输送臂",
    "工业清洗机",
    "高速抛光机",
    "自动传感多功能机",
]


def transport(a, b):
    if a == b:
        return 0
    if (a, b) in DIST_RAW:
        return math.ceil(DIST_RAW[(a, b)] / SPEED)
    if (b, a) in DIST_RAW:
        return math.ceil(DIST_RAW[(b, a)] / SPEED)
    return 10**9


def expand_processes():
    out = []
    for ws, pid, name, eqs, vol in PROCESS_RAW:
        if ws == "C" and pid == "C3":
            c_procs = [
                p for p in PROCESS_RAW if p[0] == "C" and p[1] in ("C3", "C4", "C5")
            ]
            for round in range(1, 4):
                for cp in c_procs:
                    out.append((cp[0], f"{cp[1]}#{round}", cp[2], cp[3], cp[4]))
        elif ws == "C" and pid in ("C4", "C5"):
            continue  
        else:
            out.append((ws, pid, name, eqs, vol))
    return out


def fmt_time(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h}:{m:02d}:{s:02d}"


class Scheduler:
    def __init__(self, teams=("1", "2"), priority="earliest_start", overrides=None):
        self.teams = teams
        self.priority = priority
        self.overrides = overrides or {}
        self.processes = expand_processes()
        self.proc_info = {p[1]: p for p in self.processes}
        self.ws_order = self._build_ws_order()
        self.devices = self._init_devices()
        self.proc_state = {p[1]: "pending" for p in self.processes}
        self.proc_start = {}
        self.proc_end = {}
        self.records = []
        self.proc_records = {}
    def _build_ws_order(self):
        order = {}
        for ws, pid, name, eqs, vol in self.processes:
            order.setdefault(ws, []).append(pid)
        return order
    def _init_devices(self):
        devs = {eq: [] for eq in DEVICES_BASE.keys()}
        for team in self.teams:
            for eq_type, base in DEVICES_BASE.items():
                extra = self.overrides.get(team, {}).get(eq_type, 0)
                total = base + extra
                for i in range(1, total + 1):
                    devs[eq_type].append(
                        {
                            "id": f"{eq_type}{team}-{i}",
                            "team": team,
                            "location": f"班组{team}",
                            "free_at": 0,
                        }
                    )
        return devs
    def _predecessor(self, pid):
        ws = self.proc_info[pid][0]
        seq = self.ws_order[ws]
        idx = seq.index(pid)
        return seq[idx - 1] if idx > 0 else None
    def _ready_set(self):
        ready = []
        for pid, st in self.proc_state.items():
            if st != "pending":
                continue
            pred = self._predecessor(pid)
            if pred is None or self.proc_state[pred] == "done":
                ready.append(pid)
        return ready
    def _compute_earliest(self, pid):
        ws, _, name, eqs, vol = self.proc_info[pid]
        pred = self._predecessor(pid)
        prev_end = self.proc_end[pred] if pred else 0
        type_plans = []
        for eq_type, eff in eqs:
            all_devs = self.devices[eq_type]
            n = len(all_devs)
            arrivals = [d["free_at"] + transport(d["location"], ws) for d in all_devs]
            arr_max = max(arrivals)
            t_start = max(prev_end, arr_max)
            t_dur = math.ceil(vol * 3600 / (n * eff))
            t_end = t_start + t_dur
            type_plans.append(
                {
                    "eq_type": eq_type,
                    "eff": eff,
                    "devs": list(all_devs),
                    "arrival_max": arr_max,
                    "start": t_start,
                    "dur": t_dur,
                    "end": t_end,
                }
            )
        return type_plans
    def _priority_score(self, pid, type_plans):
        start = min(t["start"] for t in type_plans)
        end = max(t["end"] for t in type_plans)
        proc_dur = max(t["dur"] for t in type_plans)
        if self.priority == "earliest_start":
            return (start, end)
        if self.priority == "earliest_end":
            return (end, start)
        if self.priority == "lpt":
            return (-proc_dur, start)
        if self.priority == "spt":
            return (proc_dur, start)
        return (start, end)
    def _execute(self, pid, type_plans):
        ws = self.proc_info[pid][0]
        proc_start = min(t["start"] for t in type_plans)
        proc_end = max(t["end"] for t in type_plans)
        for tp in type_plans:
            for d in tp["devs"]:
                self.records.append(
                    {
                        "设备编号": d["id"],
                        "设备类型": tp["eq_type"],
                        "班组": d["team"],
                        "车间": ws,
                        "起始时间(s)": tp["start"],
                        "结束时间(s)": tp["end"],
                        "持续工作时间(s)": tp["dur"],
                        "工序编号": pid,
                    }
                )
                d["location"] = ws
                d["free_at"] = tp["end"]
        self.proc_state[pid] = "done"
        self.proc_start[pid] = proc_start
        self.proc_end[pid] = proc_end
        self.proc_records[pid] = {
            "ws": ws,
            "start": proc_start,
            "end": proc_end,
        }
    def solve(self):
        while True:
            ready = self._ready_set()
            if not ready:
                break
            cands = []
            for pid in ready:
                tp = self._compute_earliest(pid)
                cands.append((self._priority_score(pid, tp), pid, tp))
            cands.sort(key=lambda x: x[0])
            _, pid, tp = cands[0]
            self._execute(pid, tp)
        makespan = max(self.proc_end.values()) if self.proc_end else 0
        return makespan, self.records


def evaluate(overrides):
    best = None
    for prio in ["earliest_start", "earliest_end", "lpt", "spt"]:
        sched = Scheduler(teams=("1", "2"), priority=prio, overrides=overrides)
        ms, _ = sched.solve()
        if best is None or ms < best["ms"]:
            best = {"ms": ms, "sched": sched, "priority": prio}
    return best


def greedy_purchase(budget=BUDGET, verbose=True):
    overrides = {"1": {}, "2": {}}
    cost = 0
    base = evaluate(overrides)
    base_ms = base["ms"]
    history = [
        {
            "cost": 0,
            "ms": base_ms,
            "action": "(初始)",
            "overrides": copy.deepcopy(overrides),
        }
    ]
    if verbose:
        print(f"初始 (无增购)  → makespan = {base_ms}s ({fmt_time(base_ms)})")
    iter_no = 0
    while True:
        iter_no += 1
        candidates = []
        for team in ("1", "2"):
            for eq, price in EQ_PRICES.items():
                if cost + price > budget:
                    continue
                trial = {t: dict(d) for t, d in overrides.items()}
                trial[team][eq] = trial[team].get(eq, 0) + 1
                trial_best = evaluate(trial)
                candidates.append(
                    {
                        "team": team,
                        "eq": eq,
                        "price": price,
                        "ms": trial_best["ms"],
                        "overrides": trial,
                    }
                )
        if not candidates:
            if verbose:
                print(f"剩余预算不足以购买任何设备，结束。")
            break
        candidates.sort(key=lambda x: x["ms"])
        best_step = candidates[0]
        if best_step["ms"] >= base_ms:
            if verbose:
                print(
                    f"轮 {iter_no}: 没有改进动作（最佳尝试 makespan={best_step["ms"]}s "
                    f"≥ 当前 {base_ms}s），结束。"
                )
            break
        improvement = base_ms - best_step["ms"]
        overrides = best_step["overrides"]
        cost += best_step["price"]
        base_ms = best_step["ms"]
        action = (
            f"+1 {best_step["eq"]} → 班组{best_step["team"]} (花 {best_step["price"]})"
        )
        history.append(
            {
                "cost": cost,
                "ms": base_ms,
                "action": action,
                "overrides": copy.deepcopy(overrides),
            }
        )
        if verbose:
            print(
                f"轮 {iter_no}: {action}  累计 {cost} 元  "
                f"→ makespan {base_ms}s (-{improvement}s)"
            )
    return overrides, cost, base_ms, history


def build_table4(records):
    df = pd.DataFrame(records)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (i, row["班组"], row["设备编号"], row["起始时间(s)"])
        return (99, row["班组"], row["设备编号"], row["起始时间(s)"])
    df["_k"] = df.apply(sort_key, axis=1)
    df = df.sort_values("_k").drop(columns="_k").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df.insert(0, "序号", range(1, len(df) + 1))
    return df[
        [
            "序号",
            "设备编号",
            "起始时间",
            "结束时间",
            "持续工作时间(s)",
            "工序编号",
            "班组",
        ]
    ]


def build_table5(overrides, cost):
    rows = []
    for eq in TYPE_ORDER:
        n1 = overrides.get("1", {}).get(eq, 0)
        n2 = overrides.get("2", {}).get(eq, 0)
        rows.append({"设备名称": eq, "班组1购买台数": n1, "班组2购买台数": n2})
    df = pd.DataFrame(rows)
    return df


def viz1_gantt_with_purchase(records, makespan, overrides, out_path):
    devs = sorted(
        {r["设备编号"] for r in records},
        key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d),
    )
    dev_idx = {d: i for i, d in enumerate(devs)}
    purchased = set()
    for team, plan in overrides.items():
        for eq, n in plan.items():
            base = DEVICES_BASE[eq]
            for i in range(base + 1, base + n + 1):
                purchased.add(f"{eq}{team}-{i}")
    fig, ax = plt.subplots(figsize=(15, max(8, 0.32 * len(devs))))
    for r in records:
        i = dev_idx[r["设备编号"]]
        ws = r["车间"]
        is_new = r["设备编号"] in purchased
        ax.barh(
            i,
            r["持续工作时间(s)"],
            left=r["起始时间(s)"],
            color=WS_COLOR[ws],
            edgecolor="#a5252b" if is_new else "#c7c7c7",
            linewidth=1.5 if is_new else 0.5,
            height=0.7,
        )
        if r["持续工作时间(s)"] > makespan * 0.02:
            ax.text(
                r["起始时间(s)"] + r["持续工作时间(s)"] / 2,
                i,
                r["工序编号"],
                ha="center",
                va="center",
                color="#c7c7c7",
                fontsize=7,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=8)
    ax.invert_yaxis()
    for i, d in enumerate(devs):
        team = "1" if "1-" in d else "2"
        ax.get_yticklabels()[i].set_color(CREW_COLOR[team])
        if d in purchased:
            ax.get_yticklabels()[i].set_fontweight("bold")
            ax.get_yticklabels()[i].set_color("#a5252b")
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        f"问题 4 设备甘特图（红色外框为新购设备）  "
        f"makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    legend.append(
        mpatches.Patch(
            facecolor="none", edgecolor="#a5252b", linewidth=1.5, label="新购设备"
        )
    )
    ax.legend(handles=legend, loc="lower right", frameon=False, ncol=6)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz2_purchase_history(history, out_path):
    costs = [h["cost"] for h in history]
    mss = [h["ms"] for h in history]
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax1.plot(
        range(len(history)),
        mss,
        marker="o",
        color="#FF8C00",
        lw=2,
        markersize=8,
        label="makespan (s)",
    )
    for i, (c, m) in enumerate(zip(costs, mss)):
        if i == 0:
            ax1.annotate(
                "初始",
                (i, m),
                textcoords="offset points",
                xytext=(8, -2),
                fontsize=9,
                color="#000000",
            )
        else:
            improvement = mss[i - 1] - m
            ax1.annotate(
                f"-{improvement}s",
                (i, m),
                textcoords="offset points",
                xytext=(8, -2),
                fontsize=8,
                color="#000000",
            )
    ax1.set_xlabel("购置轮次")
    ax1.set_ylabel("makespan (s)", color="#000000")
    ax1.tick_params(axis="y", labelcolor="#000000")
    ax1.grid(linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax2 = ax1.twinx()
    ax2.plot(
        range(len(history)),
        costs,
        marker="s",
        color="#2E8B57",
        lw=1.6,
        markersize=6,
        alpha=0.8,
        label="累计花费 (元)",
    )
    ax2.set_ylabel("累计花费 (元)", color="#000000")
    ax2.tick_params(axis="y", labelcolor="#000000")
    ax2.axhline(BUDGET, color="#a5252b", linestyle="--", alpha=0.5, lw=1)
    ax2.text(
        len(history) - 1, BUDGET, " 预算上限", color="#a5252b", fontsize=9, ha="right"
    )
    ax2.spines["top"].set_visible(False)
    ax1.set_title(
        "问题 4 贪心增量购置过程：每轮 +1 设备的 makespan 改进",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    actions = [h["action"][:18] for h in history]
    ax1.set_xticks(range(len(history)))
    ax1.set_xticklabels(actions, rotation=30, ha="right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def viz3_purchase_plan(overrides, cost, out_path):
    """购置方案柱状图"""
    eqs = TYPE_ORDER
    t1 = [overrides.get("1", {}).get(e, 0) for e in eqs]
    t2 = [overrides.get("2", {}).get(e, 0) for e in eqs]
    cost_each = [(t1[i] + t2[i]) * EQ_PRICES[e] for i, e in enumerate(eqs)]
    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(eqs))
    bw = 0.38
    bars1 = ax.bar(x - bw / 2, t1, bw, color="#2C6B4F", label="班组 1")
    bars2 = ax.bar(x + bw / 2, t2, bw, color="#E5956E", label="班组 2")
    ymax = max(t1 + t2) if (t1 + t2) else 1
    for i, (a, b) in enumerate(zip(t1, t2)):
        if a > 0:
            ax.text(
                i - bw / 2,
                a + ymax * 0.04,
                str(a),
                ha="center",
                color="#2C6B4F",
                fontweight="bold",
            )
        if b > 0:
            ax.text(
                i + bw / 2,
                b + ymax * 0.04,
                str(b),
                ha="center",
                color="#E5956E",
                fontweight="bold",
            )
        if cost_each[i] > 0:
            ax.text(
                i,
                -ymax * 0.18,
                f"类型小计\n{cost_each[i]:,} 元",
                ha="center",
                fontsize=8,
                color="#000000",
            )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    ax.set_ylabel("购买台数")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(-ymax * 0.3, max(ymax * 1.35, 1.5))
    ax.set_title(
        f"问题 4 购置方案 \n 总花费 {cost:,} 元 / 预算 {BUDGET:,} 元 "
        f"(剩余 {BUDGET - cost:,} 元)",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(out_path)
    plt.close(fig)


def viz4_workshop_gantt(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    fig, ax = plt.subplots(figsize=(15, 5.5))
    for i, ws in enumerate(ws_list):
        procs = [(pid, info) for pid, info in proc_records.items() if info["ws"] == ws]
        procs.sort(key=lambda x: x[1]["start"])
        for pid, info in procs:
            dur = info["end"] - info["start"]
            ax.barh(
                i,
                dur,
                left=info["start"],
                color=WS_COLOR[ws],
                edgecolor="#c7c7c7",
                height=0.65,
            )
            if dur > makespan * 0.022:
                ax.text(
                    info["start"] + dur / 2,
                    i,
                    pid,
                    ha="center",
                    va="center",
                    color="#c7c7c7",
                    fontsize=8.5,
                    fontweight="bold",
                )
    ax.set_yticks(range(len(ws_list)))
    ax.set_yticklabels([f"{w} 车间" for w in ws_list], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        f"问题 4 车间甘特图  makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz5_team_balance(records, makespan, out_path):
    util_eq_team = defaultdict(int)
    util_team = defaultdict(int)
    for r in records:
        util_eq_team[(r["设备类型"], r["班组"])] += r["持续工作时间(s)"]
        util_team[r["班组"]] += r["持续工作时间(s)"]
    fig, ax = plt.subplots(figsize=(11, 6))
    eqs = TYPE_ORDER
    x = np.arange(len(eqs))
    bw = 0.38
    t1 = [util_eq_team[(e, "1")] for e in eqs]
    t2 = [util_eq_team[(e, "2")] for e in eqs]
    ax.bar(x - bw / 2, t1, bw, color="#2C6B4F", label="班组 1")
    ax.bar(x + bw / 2, t2, bw, color="#E5956E", label="班组 2")
    mx = max(t1 + t2) if (t1 + t2) else 0
    for i, (a, b) in enumerate(zip(t1, t2)):
        ax.text(
            i - bw / 2, a + mx * 0.01, f"{a}", ha="center", fontsize=9, color="#2C6B4F"
        )
        ax.text(
            i + bw / 2, b + mx * 0.01, f"{b}", ha="center", fontsize=9, color="#E5956E"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(eqs, fontsize=10)
    ax.set_ylabel("累计工作时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_title(
        f"问题 4 班组工作量对比  "
        f"班组1合计 {util_team["1"]}s, 班组2合计 {util_team["2"]}s",
        fontsize=13,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False)
    fig.savefig(out_path)
    plt.close(fig)


def main():
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    print("=" * 70)
    print(f"问题 4 求解：{BUDGET:,} 元预算购置 + 调度优化")
    print("=" * 70)
    print("\n【贪心增量搜索过程】")
    overrides, cost, makespan, history = greedy_purchase(budget=BUDGET, verbose=True)
    print("\n" + "=" * 70)
    print(f">>> 完成问题 4 任务的最短时长: {makespan}s = {fmt_time(makespan)} <<<")
    print(f">>> 购置总费用: {cost:,} 元 (剩余 {BUDGET - cost:,} 元) <<<")
    print("=" * 70)
    final_best = evaluate(overrides)
    sched = final_best["sched"]
    records = sched.records
    proc_records = sched.proc_records
    proc_rows = []
    for pid in sorted(
        proc_records, key=lambda p: (proc_records[p]["ws"], proc_records[p]["start"])
    ):
        info = proc_records[pid]
        dur = info["end"] - info["start"]
        proc_rows.append(
            [
                pid,
                info["ws"],
                fmt_time(info["start"]),
                fmt_time(info["end"]),
                dur,
            ]
        )
    print("\n工序级时间表:")
    print(
        tabulate(
            proc_rows,
            headers=["工序", "车间", "起始时间", "结束时间", "耗时(s)"],
            tablefmt="pretty",
            numalign="right",
            stralign="left",
        )
    )
    table4 = build_table4(records)
    table4.to_excel(out_dir / "problem4_table4.xlsx", index=False)
    table5 = build_table5(overrides, cost)
    table5.to_excel(out_dir / "problem4_table5.xlsx", index=False)
    print("\n表 5 内容:")
    print(
        tabulate(
            table5,
            headers=table5.columns,
            tablefmt="pretty",
            showindex=False,
            stralign="center",
            numalign="center",
        )
    )
    print(f"购置设备总费用: {cost:,} 元")
    viz1_gantt_with_purchase(
        records, makespan, overrides, out_dir / "problem4_01_gantt_with_purchase.png"
    )
    viz2_purchase_history(history, out_dir / "problem4_02_purchase_history.png")
    viz3_purchase_plan(overrides, cost, out_dir / "problem4_03_purchase_plan.png")
    viz4_workshop_gantt(
        proc_records, makespan, out_dir / "problem4_04_workshop_gantt.png"
    )
    viz5_team_balance(records, makespan, out_dir / "problem4_05_team_balance.png")


if __name__ == "__main__":
    main()
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
