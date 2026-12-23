<<<<<<< HEAD
import math
from datetime import timedelta
from pathlib import Path
from tabulate import tabulate
import pandas as pd
import numpy as np

CREW1_TO_A = 400

SPEED = 2

CREW1_EQUIPMENT = {
    "自动化输送臂": [f"自动化输送臂1-{i}" for i in range(1, 5)],  # 4
    "工业清洗机": [f"工业清洗机1-{i}" for i in range(1, 6)],  # 5
    "精密灌装机": [f"精密灌装机1-{i}" for i in range(1, 6)],  # 5
    "自动传感多功能机": [f"自动传感多功能机1-{i}" for i in range(1, 2)],  # 1
    "高速抛光机": [f"高速抛光机1-{i}" for i in range(1, 2)],  # 1
}

A_PROCESSES = [
    ("A1", "缺陷填补", [("精密灌装机", 200), ("自动化输送臂", 250)], 300),
    ("A2", "表面整平", [("高速抛光机", 100), ("工业清洗机", 250)], 500),
    ("A3", "强度检测", [("自动传感多功能机", 100)], 500),
]

TYPE_ORDER = [
    "精密灌装机",
    "自动化输送臂",
    "工业清洗机",
    "高速抛光机",
    "自动传感多功能机",
]


def fmt_time(seconds: int) -> str:
    return str(timedelta(seconds=seconds))


def transport_seconds(distance_m: float, speed: float = SPEED) -> int:
    return math.ceil(distance_m / speed)


def per_type_duration(volume: float, eff_per_hour: float, n_devices: int) -> int:
    return math.ceil(volume * 3600 / (n_devices * eff_per_hour))


def solve1():
    schedule = []
    transit = transport_seconds(CREW1_TO_A)
    t = transit
    for pid, name, eqs, vol in A_PROCESSES:
        # pid: 工序号
        # ID name: 工序名
        # eqs: 需要设备
        # vol: 工程量
        per_type = []
        for eq, eff in eqs:
            # eq: 设备名
            # eff: 设备效率
            n = len(CREW1_EQUIPMENT[eq])
            d = per_type_duration(vol, eff, n)
            per_type.append((eq, eff, n, d))
        proc_dur = max(d for _, _, _, d in per_type)
        start, end = t, t + proc_dur
        # check
        # print(
        #     f"\n【{pid} {name}】 工程量 {vol} m³,  工序耗时 = {proc_dur}s ({fmt_time(proc_dur)})"
        # )
        for eq, eff, n, d in per_type:
            share = vol / n
            # check
            # print(f"  └ {eq}({eff}m³/h): {n} 台并行, 单台 {share:.2f}m³, 单台耗时 {d}s")
            for dev in CREW1_EQUIPMENT[eq][:n]:
                schedule.append(
                    {
                        "设备编号": dev,
                        "起始时间(s)": start,
                        "结束时间(s)": end,
                        "持续工作时间(s)": d,
                        "工序编号": pid,
                    }
                )
        t = end
    return schedule, t


def build_table1(schedule):
    df = pd.DataFrame(schedule)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (row["工序编号"], i, row["设备编号"])
        return (row["工序编号"], 99, row["设备编号"])
    df["temp"] = df.apply(sort_key, axis=1)
    df = df.sort_values("temp").drop(columns="temp").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df["起始时间"] = df["起始时间"].apply(lambda t: t.zfill(8))
    df["结束时间"] = df["结束时间"].apply(lambda t: t.zfill(8))
    df.insert(0, "序号", range(1, len(df) + 1))
    df = df[["序号", "设备编号", "起始时间", "结束时间", "持续工作时间(s)", "工序编号"]]
    return df


def gantt1(schedule, total, out_path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["savefig.dpi"] = 300
    plt.rcParams["savefig.bbox"] = "tight"
    PID_COLOR = {"A1": "#4A6B8A", "A2": "#6E8B72", "A3": "#C48A6E"}
    TRANSPORT_COLOR = "#888888"
    devs = list({s["设备编号"] for s in schedule})
    def dev_key(d):
        for i, t in enumerate(TYPE_ORDER):
            if d.startswith(t):
                return (i, d)
        return (99, d)
    devs.sort(key=dev_key)
    dev_idx = {d: i for i, d in enumerate(devs)}
    fig, ax = plt.subplots(figsize=(13, max(5.5, 0.42 * len(devs))))
    transit = transport_seconds(CREW1_TO_A)
    for d in devs:
        ax.barh(
            dev_idx[d],
            transit,
            left=0,
            color=TRANSPORT_COLOR,
            edgecolor="#c7c7c7",
            alpha=1,
            height=0.7,
        )
    for s in schedule:
        i = dev_idx[s["设备编号"]]
        start = s["起始时间(s)"]
        dur = s["持续工作时间(s)"]
        ax.barh(
            i,
            dur,
            left=start,
            color=PID_COLOR[s["工序编号"]],
            edgecolor="#c7c7c7",
            height=0.7,
        )
        if dur > total * 0.025:
            ax.text(
                start + dur / 2,
                i,
                f'{s["工序编号"]}\n{dur}s',
                ha="center",
                va="center",
                color="white",
                fontsize=6,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)", color="#333")
    ax.set_xlim(-total * 0.01, total * 1.04)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors="#444")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_title(
        f"问题 1 甘特图\n" f"最短时长 = {total} s = {fmt_time(total)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.axvline(total, color="red", linestyle="--", alpha=0.55, linewidth=1.2)
    ax.text(
        total,
        -0.6,
        f" {total}s",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    for x, label in [
        (transit, "设备就位"),
        (transit + 1080, "A1 完成"),
        (transit + 1080 + 18000, "A2 完成"),
    ]:
        ax.axvline(x, color="#000000", linestyle=":", alpha=0.8, linewidth=1)
    legend = [
        Patch(color=PID_COLOR["A1"], label="A1 缺陷填补"),
        Patch(color=PID_COLOR["A2"], label="A2 表面整平"),
        Patch(color=PID_COLOR["A3"], label="A3 强度检测"),
        Patch(color=TRANSPORT_COLOR, label="运输 (班组1→A)"),
    ]
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def main():
    schedule, total = solve1()
    df = build_table1(schedule)

    print("=" * 70)
    print("表 1  问题 1 调度结果")
    print("=" * 70)
    print(
        tabulate(
            df,
            headers="keys",
            tablefmt="pretty",
            showindex=False,
            numalign="center",
            stralign="center",
        )
    )
    print()
    print(f">>> 完成问题1任务的最短时长: {total} s = {fmt_time(total)} <<<\n")
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    df.to_excel(out_dir / "problem1_table1.xlsx", index=False)
    gantt1(schedule, total, out_dir / "problem1_gantt.png")


if __name__ == "__main__":
    main()
=======
import math
from datetime import timedelta
from pathlib import Path
from tabulate import tabulate
import pandas as pd
import numpy as np

CREW1_TO_A = 400

SPEED = 2

CREW1_EQUIPMENT = {
    "自动化输送臂": [f"自动化输送臂1-{i}" for i in range(1, 5)],  # 4
    "工业清洗机": [f"工业清洗机1-{i}" for i in range(1, 6)],  # 5
    "精密灌装机": [f"精密灌装机1-{i}" for i in range(1, 6)],  # 5
    "自动传感多功能机": [f"自动传感多功能机1-{i}" for i in range(1, 2)],  # 1
    "高速抛光机": [f"高速抛光机1-{i}" for i in range(1, 2)],  # 1
}

A_PROCESSES = [
    ("A1", "缺陷填补", [("精密灌装机", 200), ("自动化输送臂", 250)], 300),
    ("A2", "表面整平", [("高速抛光机", 100), ("工业清洗机", 250)], 500),
    ("A3", "强度检测", [("自动传感多功能机", 100)], 500),
]

TYPE_ORDER = [
    "精密灌装机",
    "自动化输送臂",
    "工业清洗机",
    "高速抛光机",
    "自动传感多功能机",
]


def fmt_time(seconds: int) -> str:
    return str(timedelta(seconds=seconds))


def transport_seconds(distance_m: float, speed: float = SPEED) -> int:
    return math.ceil(distance_m / speed)


def per_type_duration(volume: float, eff_per_hour: float, n_devices: int) -> int:
    return math.ceil(volume * 3600 / (n_devices * eff_per_hour))


def solve1():
    schedule = []
    transit = transport_seconds(CREW1_TO_A)
    t = transit
    for pid, name, eqs, vol in A_PROCESSES:
        # pid: 工序号
        # ID name: 工序名
        # eqs: 需要设备
        # vol: 工程量
        per_type = []
        for eq, eff in eqs:
            # eq: 设备名
            # eff: 设备效率
            n = len(CREW1_EQUIPMENT[eq])
            d = per_type_duration(vol, eff, n)
            per_type.append((eq, eff, n, d))
        proc_dur = max(d for _, _, _, d in per_type)
        start, end = t, t + proc_dur
        # check
        # print(
        #     f"\n【{pid} {name}】 工程量 {vol} m³,  工序耗时 = {proc_dur}s ({fmt_time(proc_dur)})"
        # )
        for eq, eff, n, d in per_type:
            share = vol / n
            # check
            # print(f"  └ {eq}({eff}m³/h): {n} 台并行, 单台 {share:.2f}m³, 单台耗时 {d}s")
            for dev in CREW1_EQUIPMENT[eq][:n]:
                schedule.append(
                    {
                        "设备编号": dev,
                        "起始时间(s)": start,
                        "结束时间(s)": end,
                        "持续工作时间(s)": d,
                        "工序编号": pid,
                    }
                )
        t = end
    return schedule, t


def build_table1(schedule):
    df = pd.DataFrame(schedule)
    def sort_key(row):
        for i, t in enumerate(TYPE_ORDER):
            if row["设备编号"].startswith(t):
                return (row["工序编号"], i, row["设备编号"])
        return (row["工序编号"], 99, row["设备编号"])
    df["temp"] = df.apply(sort_key, axis=1)
    df = df.sort_values("temp").drop(columns="temp").reset_index(drop=True)
    df["起始时间"] = df["起始时间(s)"].apply(fmt_time)
    df["结束时间"] = df["结束时间(s)"].apply(fmt_time)
    df["起始时间"] = df["起始时间"].apply(lambda t: t.zfill(8))
    df["结束时间"] = df["结束时间"].apply(lambda t: t.zfill(8))
    df.insert(0, "序号", range(1, len(df) + 1))
    df = df[["序号", "设备编号", "起始时间", "结束时间", "持续工作时间(s)", "工序编号"]]
    return df


def gantt1(schedule, total, out_path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["savefig.dpi"] = 300
    plt.rcParams["savefig.bbox"] = "tight"
    PID_COLOR = {"A1": "#4A6B8A", "A2": "#6E8B72", "A3": "#C48A6E"}
    TRANSPORT_COLOR = "#888888"
    devs = list({s["设备编号"] for s in schedule})
    def dev_key(d):
        for i, t in enumerate(TYPE_ORDER):
            if d.startswith(t):
                return (i, d)
        return (99, d)
    devs.sort(key=dev_key)
    dev_idx = {d: i for i, d in enumerate(devs)}
    fig, ax = plt.subplots(figsize=(13, max(5.5, 0.42 * len(devs))))
    transit = transport_seconds(CREW1_TO_A)
    for d in devs:
        ax.barh(
            dev_idx[d],
            transit,
            left=0,
            color=TRANSPORT_COLOR,
            edgecolor="#c7c7c7",
            alpha=1,
            height=0.7,
        )
    for s in schedule:
        i = dev_idx[s["设备编号"]]
        start = s["起始时间(s)"]
        dur = s["持续工作时间(s)"]
        ax.barh(
            i,
            dur,
            left=start,
            color=PID_COLOR[s["工序编号"]],
            edgecolor="#c7c7c7",
            height=0.7,
        )
        if dur > total * 0.025:
            ax.text(
                start + dur / 2,
                i,
                f'{s["工序编号"]}\n{dur}s',
                ha="center",
                va="center",
                color="white",
                fontsize=6,
                fontweight="bold",
            )
    ax.set_yticks(range(len(devs)))
    ax.set_yticklabels(devs, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("时间 (s)", color="#333")
    ax.set_xlim(-total * 0.01, total * 1.04)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors="#444")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_title(
        f"问题 1 甘特图\n" f"最短时长 = {total} s = {fmt_time(total)}",
        fontsize=14,
        color="#000000",
        pad=14,
        fontweight="bold",
    )
    ax.axvline(total, color="red", linestyle="--", alpha=0.55, linewidth=1.2)
    ax.text(
        total,
        -0.6,
        f" {total}s",
        color="red",
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )
    for x, label in [
        (transit, "设备就位"),
        (transit + 1080, "A1 完成"),
        (transit + 1080 + 18000, "A2 完成"),
    ]:
        ax.axvline(x, color="#000000", linestyle=":", alpha=0.8, linewidth=1)
    legend = [
        Patch(color=PID_COLOR["A1"], label="A1 缺陷填补"),
        Patch(color=PID_COLOR["A2"], label="A2 表面整平"),
        Patch(color=PID_COLOR["A3"], label="A3 强度检测"),
        Patch(color=TRANSPORT_COLOR, label="运输 (班组1→A)"),
    ]
    ax.legend(
        handles=legend,
        loc="upper right",
        bbox_to_anchor=(0.95, 0.95),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out_path)
    plt.close(fig)


def main():
    schedule, total = solve1()
    df = build_table1(schedule)

    print("=" * 70)
    print("表 1  问题 1 调度结果")
    print("=" * 70)
    print(
        tabulate(
            df,
            headers="keys",
            tablefmt="pretty",
            showindex=False,
            numalign="center",
            stralign="center",
        )
    )
    print()
    print(f">>> 完成问题1任务的最短时长: {total} s = {fmt_time(total)} <<<\n")
    out_dir = Path(__file__).parent / "outputs"
    out_dir.mkdir(exist_ok=True)
    df.to_excel(out_dir / "problem1_table1.xlsx", index=False)
    gantt1(schedule, total, out_dir / "problem1_gantt.png")


if __name__ == "__main__":
    main()
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
