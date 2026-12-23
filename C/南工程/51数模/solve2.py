<<<<<<< HEAD
import math
from collections import defaultdict
from pathlib import Path
from tabulate import tabulate
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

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

SPEED = 2  # m/s

DEVICES_CREW1 = {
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
    """将秒数转换为 H:MM:SS 格式，无 day 前缀"""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h}:{m:02d}:{s:02d}"


class Scheduler:
    def __init__(self, team="1", priority="earliest_start"):
        self.team = team
        self.priority = priority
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
        devs = {}
        for eq_type, count in DEVICES_CREW1.items():
            devs[eq_type] = []
            for i in range(1, count + 1):
                devs[eq_type].append(
                    {
                        "id": f"{eq_type}{self.team}-{i}",
                        "location": f"班组{self.team}",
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
            "type_plans": type_plans,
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


def build_table2(records):
    df = pd.DataFrame(records)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (i, row["设备编号"], row["起始时间(s)"])
        return (99, row["设备编号"], row["起始时间(s)"])
    df["temp"] = df.apply(sort_key, axis=1)
    df = df.sort_values("temp").drop(columns="temp").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df["起始时间"] = df["起始时间"].apply(lambda t: t.zfill(8))
    df["结束时间"] = df["结束时间"].apply(lambda t: t.zfill(8))
    df.insert(0, "序号", range(1, len(df) + 1))
    out = df[
        ["序号", "设备编号", "起始时间", "结束时间", "持续工作时间(s)", "工序编号"]
    ]
    return out, df


def viz1_gantt_devices(records_full, makespan, out_path):
    devs = sorted(
        {r["设备编号"] for r in records_full},
        key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d),
    )
    dev_idx = {d: i for i, d in enumerate(devs)}
    fig, ax = plt.subplots(figsize=(15, max(7, 0.42 * len(devs))))
    for r in records_full:
        i = dev_idx[r["设备编号"]]
        ws = r["车间"]
        ax.barh(
            i,
            r["持续工作时间(s)"],
            left=r["起始时间(s)"],
            color=WS_COLOR[ws],
            edgecolor="#c7c7c7",
            height=0.7,
        )
        if r["持续工作时间(s)"] > makespan * 0.018:
            ax.text(
                r["起始时间(s)"] + r["持续工作时间(s)"] / 2,
                i,
                r["工序编号"],
                ha="center",
                va="center",
                color="#c7c7c7",
                fontsize=7.5,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.text(
        makespan,
        -0.6,
        f" makespan = {makespan}s \n ({fmt_time(makespan)})",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    ax.set_title(
        f"问题 2 设备甘特图  \n makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    ax.legend(handles=legend, loc="lower right", frameon=False, ncol=5)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 1),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz2_gantt_workshops(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    fig, ax = plt.subplots(figsize=(15, 5.5))
    for i, ws in enumerate(ws_list):
        procs = [(pid, info) for pid, info in proc_records.items() if info["ws"] == ws]
        procs.sort(key=lambda x: x[1]["start"])
        for pid, info in procs:
            ax.barh(
                i,
                info["end"] - info["start"],
                left=info["start"],
                color=WS_COLOR[ws],
                edgecolor="#c7c7c7",
                height=0.65,
            )
            dur = info["end"] - info["start"]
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
    ax.text(
        makespan,
        -0.6,
        f" makespan = {makespan}s  \n ({fmt_time(makespan)})",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    ax.set_title(
        "问题 2 车间甘特图：\n5 间车间作业并行情况",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz3_device_utilization(records_full, makespan, out_path):
    util = defaultdict(int)
    for r in records_full:
        util[r["设备编号"]] += r["持续工作时间(s)"]
    devs = sorted(
        util.keys(), key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d)
    )
    rates = [util[d] / makespan * 100 for d in devs]
    colors = [EQ_COLOR[[t for t in TYPE_ORDER if d.startswith(t)][0]] for d in devs]
    fig, ax = plt.subplots(figsize=(11, max(7, 0.4 * len(devs))))
    bars = ax.barh(range(len(devs)), rates, color=colors, edgecolor="#c7c7c7")
    for i, (d, r) in enumerate(zip(devs, rates)):
        ax.text(
            r + 1.2,
            i,
            f"{r:.1f}% ({util[d]}s)",
            va="center",
            color="#000000",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("利用率 (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(rates) * 1.18)
    ax.set_title(
        f"问题 2 班组 1 设备利用率（基于 makespan = {makespan}s）",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=EQ_COLOR[t], label=t) for t in TYPE_ORDER]
    ax.legend(handles=legend, loc="lower right", frameon=False)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz4_resource_load(records_full, makespan, out_path):
    """资源同时占用变化曲线：每类设备在每个时刻有几台正在工作"""
    eq_types = list(DEVICES_CREW1.keys())
    events = defaultdict(list)
    for r in records_full:
        eq = r["设备类型"]
        events[eq].append((r["起始时间(s)"], +1))
        events[eq].append((r["结束时间(s)"], -1))
    fig, ax = plt.subplots(figsize=(13, 6))
    for eq in eq_types:
        ev = sorted(events[eq])
        ts = [0]
        ys = [0]
        cnt = 0
        for t, delta in ev:
            ts.append(t)
            ys.append(cnt)
            cnt += delta
            ts.append(t)
            ys.append(cnt)
        ts.append(makespan)
        ys.append(cnt)
        ax.plot(
            ts, ys, label=f"{eq} (上限 {DEVICES_CREW1[eq]})", color=EQ_COLOR[eq], lw=1.8
        )
        ax.fill_between(ts, ys, alpha=0.12, color=EQ_COLOR[eq])
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("同时使用台数")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(linestyle="--", alpha=0.4)
    ax.set_title(
        "问题 2 各类设备同时占用台数随时间变化",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(out_path)
    plt.close(fig)


def viz5_workshop_completion(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    starts = []
    ends = []
    durs = []
    for ws in ws_list:
        ps = [info for pid, info in proc_records.items() if info["ws"] == ws]
        starts.append(min(p["start"] for p in ps))
        ends.append(max(p["end"] for p in ps))
        durs.append(ends[-1] - starts[-1])
    fig, ax = plt.subplots(figsize=(11, 5.5))
    y = np.arange(len(ws_list))
    for i, w in enumerate(ws_list):
        ax.barh(
            i,
            ends[i] - starts[i],
            left=starts[i],
            color=WS_COLOR[w],
            edgecolor="#c7c7c7",
            height=0.55,
        )
        ax.text(
            starts[i],
            i + 0.35,
            f"{fmt_time(starts[i])}",
            fontsize=8.5,
            color="#000000",
            ha="left",
        )
        ax.text(
            ends[i],
            i + 0.35,
            f"{fmt_time(ends[i])}",
            fontsize=8.5,
            color="#000000",
            ha="left",
        )
        ax.text(
            starts[i] + (ends[i] - starts[i]) / 2,
            i,
            f"{durs[i]}s",
            ha="center",
            va="center",
            color="#c7c7c7",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_yticks(y)
    ax.set_yticklabels([f"{w} 车间" for w in ws_list], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        "问题 2 各车间起止时刻与持续时间",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz6_process_durations(proc_records, makespan, out_path):
    rows = []
    for pid, info in proc_records.items():
        rows.append((pid, info["ws"], info["end"] - info["start"]))
    rows.sort(key=lambda x: -x[2])
    fig, ax = plt.subplots(figsize=(11, max(8, 0.34 * len(rows))))
    labels = [f"{p}" for p, _, _ in rows]
    durs = [d for _, _, d in rows]
    colors = [WS_COLOR[w] for _, w, _ in rows]
    bars = ax.barh(range(len(rows)), durs, color=colors, edgecolor="#c7c7c7")
    for i, (p, w, d) in enumerate(rows):
        ax.text(
            d + max(durs) * 0.01,
            i,
            f"{d}s ({fmt_time(d)})",
            va="center",
            color="#000000",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("工序耗时 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(durs) * 1.22)
    ax.set_title(
        "问题 2 工序耗时排名（从长到短）",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    ax.legend(handles=legend, loc="lower right", frameon=False)
    fig.savefig(out_path)
    plt.close(fig)


def viz7_strategy_comparison(strategy_results, out_path):
    items = sorted(strategy_results.items(), key=lambda x: x[1])
    names = [k for k, _ in items]
    vals = [v for _, v in items]
    colors = ["#5C7A6E" if v == min(vals) else "#2C5B6A" for v in vals]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(names, vals, color=colors, edgecolor="#c7c7c7", width=0.55)
    for bar, v in zip(bars, vals):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + max(vals) * 0.015,
            f"{v}s\n{fmt_time(v)}",
            ha="center",
            color="#000000",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylabel("makespan (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.set_title(
        "问题 2 不同调度启发式策略的 makespan 对比",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def main():
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    results = {}
    best = None
    print("\n各策略 makespan:")
    for prio in ["earliest_start", "earliest_end", "lpt", "spt"]:
        sched = Scheduler(team="1", priority=prio)
        ms, _ = sched.solve()
        results[prio] = ms
        print(f"  策略 {prio:<18} →  {ms}s ({fmt_time(ms)})")
        if best is None or ms < best["ms"]:
            best = {"ms": ms, "sched": sched, "priority": prio}
    print(f"\n最优策略: {best["priority"]}")
    sched = best["sched"]
    records = sched.records
    proc_records = sched.proc_records
    makespan = best["ms"]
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
    print("\n工序级时间表：")
    print(
        tabulate(
            proc_rows,
            headers=["工序", "车间", "起始时间", "结束时间", "耗时(s)"],
            tablefmt="pretty",
            numalign="right",
            stralign="left",
        )
    )
    table, full = build_table2(records)
    table.to_excel(out_dir / "problem2_table2.xlsx", index=False)
    viz1_gantt_devices(records, makespan, out_dir / "problem2_01_gantt_devices.png")
    viz2_gantt_workshops(
        proc_records, makespan, out_dir / "problem2_02_gantt_workshops.png"
    )
    viz3_device_utilization(
        records, makespan, out_dir / "problem2_03_device_utilization.png"
    )
    viz4_resource_load(records, makespan, out_dir / "problem2_04_resource_load.png")
    viz5_workshop_completion(
        proc_records, makespan, out_dir / "problem2_05_workshop_completion.png"
    )
    viz6_process_durations(
        proc_records, makespan, out_dir / "problem2_06_process_durations.png"
    )
    viz7_strategy_comparison(results, out_dir / "problem2_07_strategy_comparison.png")
    print(f"\n>>> 完成问题 2 任务的最短时长: {makespan} s = {fmt_time(makespan)} <<<\n")


if __name__ == "__main__":
    main()
=======
import math
from collections import defaultdict
from pathlib import Path
from tabulate import tabulate
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["savefig.facecolor"] = "white"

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

SPEED = 2  # m/s

DEVICES_CREW1 = {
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
    """将秒数转换为 H:MM:SS 格式，无 day 前缀"""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h}:{m:02d}:{s:02d}"


class Scheduler:
    def __init__(self, team="1", priority="earliest_start"):
        self.team = team
        self.priority = priority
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
        devs = {}
        for eq_type, count in DEVICES_CREW1.items():
            devs[eq_type] = []
            for i in range(1, count + 1):
                devs[eq_type].append(
                    {
                        "id": f"{eq_type}{self.team}-{i}",
                        "location": f"班组{self.team}",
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
            "type_plans": type_plans,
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


def build_table2(records):
    df = pd.DataFrame(records)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (i, row["设备编号"], row["起始时间(s)"])
        return (99, row["设备编号"], row["起始时间(s)"])
    df["temp"] = df.apply(sort_key, axis=1)
    df = df.sort_values("temp").drop(columns="temp").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df["起始时间"] = df["起始时间"].apply(lambda t: t.zfill(8))
    df["结束时间"] = df["结束时间"].apply(lambda t: t.zfill(8))
    df.insert(0, "序号", range(1, len(df) + 1))
    out = df[
        ["序号", "设备编号", "起始时间", "结束时间", "持续工作时间(s)", "工序编号"]
    ]
    return out, df


def viz1_gantt_devices(records_full, makespan, out_path):
    devs = sorted(
        {r["设备编号"] for r in records_full},
        key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d),
    )
    dev_idx = {d: i for i, d in enumerate(devs)}
    fig, ax = plt.subplots(figsize=(15, max(7, 0.42 * len(devs))))
    for r in records_full:
        i = dev_idx[r["设备编号"]]
        ws = r["车间"]
        ax.barh(
            i,
            r["持续工作时间(s)"],
            left=r["起始时间(s)"],
            color=WS_COLOR[ws],
            edgecolor="#c7c7c7",
            height=0.7,
        )
        if r["持续工作时间(s)"] > makespan * 0.018:
            ax.text(
                r["起始时间(s)"] + r["持续工作时间(s)"] / 2,
                i,
                r["工序编号"],
                ha="center",
                va="center",
                color="#c7c7c7",
                fontsize=7.5,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.text(
        makespan,
        -0.6,
        f" makespan = {makespan}s \n ({fmt_time(makespan)})",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    ax.set_title(
        f"问题 2 设备甘特图  \n makespan = {makespan}s = {fmt_time(makespan)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    ax.legend(handles=legend, loc="lower right", frameon=False, ncol=5)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 1),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz2_gantt_workshops(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    fig, ax = plt.subplots(figsize=(15, 5.5))
    for i, ws in enumerate(ws_list):
        procs = [(pid, info) for pid, info in proc_records.items() if info["ws"] == ws]
        procs.sort(key=lambda x: x[1]["start"])
        for pid, info in procs:
            ax.barh(
                i,
                info["end"] - info["start"],
                left=info["start"],
                color=WS_COLOR[ws],
                edgecolor="#c7c7c7",
                height=0.65,
            )
            dur = info["end"] - info["start"]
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
    ax.text(
        makespan,
        -0.6,
        f" makespan = {makespan}s  \n ({fmt_time(makespan)})",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    ax.set_title(
        "问题 2 车间甘特图：\n5 间车间作业并行情况",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz3_device_utilization(records_full, makespan, out_path):
    util = defaultdict(int)
    for r in records_full:
        util[r["设备编号"]] += r["持续工作时间(s)"]
    devs = sorted(
        util.keys(), key=lambda d: ([t for t in TYPE_ORDER if d.startswith(t)][0], d)
    )
    rates = [util[d] / makespan * 100 for d in devs]
    colors = [EQ_COLOR[[t for t in TYPE_ORDER if d.startswith(t)][0]] for d in devs]
    fig, ax = plt.subplots(figsize=(11, max(7, 0.4 * len(devs))))
    bars = ax.barh(range(len(devs)), rates, color=colors, edgecolor="#c7c7c7")
    for i, (d, r) in enumerate(zip(devs, rates)):
        ax.text(
            r + 1.2,
            i,
            f"{r:.1f}% ({util[d]}s)",
            va="center",
            color="#000000",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("利用率 (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(rates) * 1.18)
    ax.set_title(
        f"问题 2 班组 1 设备利用率（基于 makespan = {makespan}s）",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=EQ_COLOR[t], label=t) for t in TYPE_ORDER]
    ax.legend(handles=legend, loc="lower right", frameon=False)
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz4_resource_load(records_full, makespan, out_path):
    """资源同时占用变化曲线：每类设备在每个时刻有几台正在工作"""
    eq_types = list(DEVICES_CREW1.keys())
    events = defaultdict(list)
    for r in records_full:
        eq = r["设备类型"]
        events[eq].append((r["起始时间(s)"], +1))
        events[eq].append((r["结束时间(s)"], -1))
    fig, ax = plt.subplots(figsize=(13, 6))
    for eq in eq_types:
        ev = sorted(events[eq])
        ts = [0]
        ys = [0]
        cnt = 0
        for t, delta in ev:
            ts.append(t)
            ys.append(cnt)
            cnt += delta
            ts.append(t)
            ys.append(cnt)
        ts.append(makespan)
        ys.append(cnt)
        ax.plot(
            ts, ys, label=f"{eq} (上限 {DEVICES_CREW1[eq]})", color=EQ_COLOR[eq], lw=1.8
        )
        ax.fill_between(ts, ys, alpha=0.12, color=EQ_COLOR[eq])
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("同时使用台数")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(linestyle="--", alpha=0.4)
    ax.set_title(
        "问题 2 各类设备同时占用台数随时间变化",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(out_path)
    plt.close(fig)


def viz5_workshop_completion(proc_records, makespan, out_path):
    ws_list = ["A", "B", "C", "D", "E"]
    starts = []
    ends = []
    durs = []
    for ws in ws_list:
        ps = [info for pid, info in proc_records.items() if info["ws"] == ws]
        starts.append(min(p["start"] for p in ps))
        ends.append(max(p["end"] for p in ps))
        durs.append(ends[-1] - starts[-1])
    fig, ax = plt.subplots(figsize=(11, 5.5))
    y = np.arange(len(ws_list))
    for i, w in enumerate(ws_list):
        ax.barh(
            i,
            ends[i] - starts[i],
            left=starts[i],
            color=WS_COLOR[w],
            edgecolor="#c7c7c7",
            height=0.55,
        )
        ax.text(
            starts[i],
            i + 0.35,
            f"{fmt_time(starts[i])}",
            fontsize=8.5,
            color="#000000",
            ha="left",
        )
        ax.text(
            ends[i],
            i + 0.35,
            f"{fmt_time(ends[i])}",
            fontsize=8.5,
            color="#000000",
            ha="left",
        )
        ax.text(
            starts[i] + (ends[i] - starts[i]) / 2,
            i,
            f"{durs[i]}s",
            ha="center",
            va="center",
            color="#c7c7c7",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_yticks(y)
    ax.set_yticklabels([f"{w} 车间" for w in ws_list], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.axvline(makespan, color="red", linestyle="--", alpha=0.6, linewidth=1.2)
    ax.set_title(
        "问题 2 各车间起止时刻与持续时间",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def viz6_process_durations(proc_records, makespan, out_path):
    rows = []
    for pid, info in proc_records.items():
        rows.append((pid, info["ws"], info["end"] - info["start"]))
    rows.sort(key=lambda x: -x[2])
    fig, ax = plt.subplots(figsize=(11, max(8, 0.34 * len(rows))))
    labels = [f"{p}" for p, _, _ in rows]
    durs = [d for _, _, d in rows]
    colors = [WS_COLOR[w] for _, w, _ in rows]
    bars = ax.barh(range(len(rows)), durs, color=colors, edgecolor="#c7c7c7")
    for i, (p, w, d) in enumerate(rows):
        ax.text(
            d + max(durs) * 0.01,
            i,
            f"{d}s ({fmt_time(d)})",
            va="center",
            color="#000000",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("工序耗时 (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(durs) * 1.22)
    ax.set_title(
        "问题 2 工序耗时排名（从长到短）",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    legend = [mpatches.Patch(color=WS_COLOR[w], label=f"{w} 车间") for w in "ABCDE"]
    ax.legend(handles=legend, loc="lower right", frameon=False)
    fig.savefig(out_path)
    plt.close(fig)


def viz7_strategy_comparison(strategy_results, out_path):
    items = sorted(strategy_results.items(), key=lambda x: x[1])
    names = [k for k, _ in items]
    vals = [v for _, v in items]
    colors = ["#5C7A6E" if v == min(vals) else "#2C5B6A" for v in vals]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(names, vals, color=colors, edgecolor="#c7c7c7", width=0.55)
    for bar, v in zip(bars, vals):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + max(vals) * 0.015,
            f"{v}s\n{fmt_time(v)}",
            ha="center",
            color="#000000",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylabel("makespan (s)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.set_title(
        "问题 2 不同调度启发式策略的 makespan 对比",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    fig.savefig(out_path)
    plt.close(fig)


def main():
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    results = {}
    best = None
    print("\n各策略 makespan:")
    for prio in ["earliest_start", "earliest_end", "lpt", "spt"]:
        sched = Scheduler(team="1", priority=prio)
        ms, _ = sched.solve()
        results[prio] = ms
        print(f"  策略 {prio:<18} →  {ms}s ({fmt_time(ms)})")
        if best is None or ms < best["ms"]:
            best = {"ms": ms, "sched": sched, "priority": prio}
    print(f"\n最优策略: {best["priority"]}")
    sched = best["sched"]
    records = sched.records
    proc_records = sched.proc_records
    makespan = best["ms"]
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
    print("\n工序级时间表：")
    print(
        tabulate(
            proc_rows,
            headers=["工序", "车间", "起始时间", "结束时间", "耗时(s)"],
            tablefmt="pretty",
            numalign="right",
            stralign="left",
        )
    )
    table, full = build_table2(records)
    table.to_excel(out_dir / "problem2_table2.xlsx", index=False)
    viz1_gantt_devices(records, makespan, out_dir / "problem2_01_gantt_devices.png")
    viz2_gantt_workshops(
        proc_records, makespan, out_dir / "problem2_02_gantt_workshops.png"
    )
    viz3_device_utilization(
        records, makespan, out_dir / "problem2_03_device_utilization.png"
    )
    viz4_resource_load(records, makespan, out_dir / "problem2_04_resource_load.png")
    viz5_workshop_completion(
        proc_records, makespan, out_dir / "problem2_05_workshop_completion.png"
    )
    viz6_process_durations(
        proc_records, makespan, out_dir / "problem2_06_process_durations.png"
    )
    viz7_strategy_comparison(results, out_dir / "problem2_07_strategy_comparison.png")
    print(f"\n>>> 完成问题 2 任务的最短时长: {makespan} s = {fmt_time(makespan)} <<<\n")


if __name__ == "__main__":
    main()
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
