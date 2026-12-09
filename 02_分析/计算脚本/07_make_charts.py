# 202471018 潘彦孜
"""报告图表：流程图、归因结构、SLA 双口径、政策前后、评测通过率。"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
OUT = ROOT / "04_报告" / "图表"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#17324d"
TEAL = "#0f766e"
AMBER = "#b45309"
GREY = "#8a9aa6"
LIGHT = "#dbe5ec"
RED = "#a33a3a"

plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 180
plt.rcParams["savefig.dpi"] = 180


def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#c9d6df")
    ax.spines["bottom"].set_color("#c9d6df")
    ax.tick_params(colors="#3f5563", labelsize=9)
    ax.grid(axis="x", color="#edf2f5", linewidth=0.8)
    ax.set_axisbelow(True)


def flow() -> None:
    fig, ax = plt.subplots(figsize=(12.2, 4.1))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4)
    ax.axis("off")
    boxes = [
        ("01 原始材料", "2 表 + 1 增量\n3 版政策 + FAQ", "#eef4f7", NAVY),
        ("02 清洗与基准", "去重 / 空文本\n30 条人工标注", "#e8f4f1", TEAL),
        ("03 分析与知识化", "六类归因 / SLA\n30 条知识条目", "#fff4e5", AMBER),
        ("04 助手与评测", "拒答 / 定版 / 引用\n28 题 + 压力 + 盲测", "#eef4f7", NAVY),
        ("05 报告与留痕", "8—12 页正文\n过程材料可复查", "#e8f4f1", TEAL),
    ]
    w, h, gap = 2.0, 1.8, 0.25
    x = 0.35
    centers = []
    for i, (title, body, fill, color) in enumerate(boxes):
        box = FancyBboxPatch((x, 1.1), w, h, boxstyle="round,pad=0.06,rounding_size=0.14", linewidth=1.2, edgecolor=color, facecolor=fill)
        ax.add_patch(box)
        ax.text(x + w / 2, 2.45, title, ha="center", va="center", fontsize=11.5, weight="bold", color=color)
        ax.text(x + w / 2, 1.72, body, ha="center", va="center", fontsize=9.2, color="#3f5563", linespacing=1.5)
        centers.append(x + w / 2)
        if i < len(boxes) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.02, 2.0), (x + w + gap - 0.02, 2.0), arrowstyle="-|>", mutation_scale=13, color="#9fb2bf", linewidth=1.1))
        x += w + gap
    ax.text(0.35, 3.55, "从原始表到可追问的客服助手：五段流水线", fontsize=14, weight="bold", color=NAVY)
    ax.text(0.35, 0.55, "关键控制点：所有数字可回表；所有回答可回条款；所有结论附证伪条件。", fontsize=9.5, color="#5f7482")
    fig.tight_layout()
    fig.savefig(OUT / "图1_分析流程.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def attribution() -> None:
    main = pd.read_csv(MID / "归因分布_main.csv", encoding="utf-8-sig").set_index("primary_label")
    ext = pd.read_csv(MID / "归因分布_ext.csv", encoding="utf-8-sig").set_index("primary_label")
    labels = ["服务响应", "履约时效", "质量与破损", "描述偏差", "退换流程", "证据不足"]
    labels = [x for x in labels if x in main.index]
    mv = [main.loc[x, "share_pct"] for x in labels]
    ev = [ext.loc[x, "share_pct"] if x in ext.index else 0 for x in labels]
    y = list(range(len(labels)))
    fig, ax = plt.subplots(figsize=(10.8, 4.9))
    ax.barh([i + 0.19 for i in y], mv, height=0.34, color=NAVY, label="主表 2025-06—2026-11（n=1,466）")
    ax.barh([i - 0.19 for i in y], ev, height=0.34, color=AMBER, label="12 月增量（n=175）")
    for i, v in enumerate(mv):
        ax.text(v + 0.6, i + 0.19, f"{v:.1f}%", va="center", fontsize=9, color=NAVY)
    for i, v in enumerate(ev):
        ax.text(v + 0.6, i - 0.19, f"{v:.1f}%", va="center", fontsize=9, color=AMBER)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 40)
    ax.set_xlabel("占 1—2 星差评比例（%）", fontsize=10)
    ax.set_title("差评归因结构：服务响应与履约时效合计接近一半", fontsize=14, weight="bold", color=NAVY, loc="left", pad=30)
    ax.text(0, 1.015, "规则归因，分母为 1—2 星差评；空文本单列“证据不足”，不外推。", transform=ax.transAxes, fontsize=9, color="#607482")
    style(ax)
    ax.legend(frameon=False, fontsize=8.8, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "图2_差评归因结构.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def sla() -> None:
    df = pd.read_csv(MID / "问题类型_工时与SLA.csv", encoding="utf-8-sig")
    order = ["服务态度", "价格", "物流", "尺码", "功能", "质量", "售后"]
    df = df.set_index("issue_type").loc[order]
    y = list(range(len(df)))
    fig, ax = plt.subplots(figsize=(10.8, 5.0))
    ax.barh([i + 0.19 for i in y], df["first_breach"], height=0.34, color=TEAL, label="首次响应超时")
    ax.barh([i - 0.19 for i in y], df["resolve_breach"], height=0.34, color=GREY, label="解决时长超时（=原始 sla_breach）")
    for i, (a, b) in enumerate(zip(df["first_breach"], df["resolve_breach"])):
        ax.text(a + 0.8, i + 0.19, f"{a:.1f}%", va="center", fontsize=8.8, color=TEAL)
        ax.text(b + 0.8, i - 0.19, f"{b:.1f}%", va="center", fontsize=8.8, color="#526673")
    ax.set_yticks(y)
    ax.set_yticklabels(order, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.set_xlabel("超时率（%）", fontsize=10)
    ax.set_title("同一批工单，两种超时口径：71.5% 不是首响超时", fontsize=14, weight="bold", color=NAVY, loc="left", pad=30)
    ax.text(0, 1.015, "原始 sla_breach 与 resolve_h > sla_hours 完全一致；首次响应超时单独计算。", transform=ax.transAxes, fontsize=9, color="#607482")
    style(ax)
    ax.legend(frameon=False, fontsize=8.8, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "图3_SLA双口径.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def policy() -> None:
    df = pd.read_csv(MID / "政策版本_工单指标.csv", encoding="utf-8-sig").set_index("version")
    metrics = [("after_sales", "售后类工单占比"), ("first_breach", "首次响应超时率"), ("escalated", "升级率")]
    fig, ax = plt.subplots(figsize=(10.4, 4.6))
    x = range(len(metrics))
    v1 = [df.loc["v1", m] for m, _ in metrics]
    v2 = [df.loc["v2", m] for m, _ in metrics]
    ax.bar([i - 0.18 for i in x], v1, width=0.34, color=GREY, label="v1.0（n=1,521）")
    ax.bar([i + 0.18 for i in x], v2, width=0.34, color=TEAL, label="v2.0（n=1,210）")
    for i, (a, b) in enumerate(zip(v1, v2)):
        ax.text(i - 0.18, a + 0.45, f"{a:.2f}%", ha="center", fontsize=9, color="#526673")
        ax.text(i + 0.18, b + 0.45, f"{b:.2f}%", ha="center", fontsize=9, color=TEAL)
        ax.annotate(f"{b - a:+.2f}pp", xy=(i + 0.18, b + 2.2), ha="center", fontsize=8.8, color=AMBER)
    ax.set_xticks(list(x))
    ax.set_xticklabels([n for _, n in metrics], fontsize=10)
    ax.set_ylim(0, 24)
    ax.set_ylabel("比例（%）", fontsize=10)
    ax.set_title("v2 上线前后：售后占比升，首响超时与升级率降", fontsize=14, weight="bold", color=NAVY, loc="left", pad=30)
    ax.text(0, 1.015, "按工单创建日期分版；v1 2025-06—2026-03，v2 2026-04—2026-11。", transform=ax.transAxes, fontsize=9, color="#607482")
    style(ax)
    ax.legend(frameon=False, fontsize=8.8, loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "图4_政策前后指标.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def evaluation() -> None:
    summary = json.loads((MID / "评测准确率.json").read_text(encoding="utf-8"))
    type_labels = {"normal": "正常题", "version": "版本题", "conflict": "冲突题", "refusal": "拒答题"}
    types = list(type_labels)
    pass_counts = [summary["by_type"][t]["pass"] for t in types]
    totals = [summary["by_type"][t]["n"] for t in types]
    rates = [p / n * 100 for p, n in zip(pass_counts, totals)]
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.4), gridspec_kw={"width_ratios": [1.35, 1]})
    ax = axes[0]
    bars = ax.bar([type_labels[t] for t in types], rates, color=[NAVY, TEAL, AMBER, GREY], width=0.55)
    for b, p, n in zip(bars, pass_counts, totals):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{p}/{n}", ha="center", fontsize=9.5, color=NAVY)
    ax.set_ylim(0, 112)
    ax.set_ylabel("通过率（%）", fontsize=10)
    ax.set_title("设计集 28 题：按题型", fontsize=12, weight="bold", color=NAVY, loc="left")
    style(ax)

    ax = axes[1]
    names = ["设计集", "压力首跑", "压力修正", "盲测"]
    vals = [100, 60, 100, 100]
    colors = [TEAL, RED, TEAL, NAVY]
    bars = ax.barh(names[::-1], vals[::-1], color=colors[::-1], height=0.48)
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 2, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=9.5, color="#314c5b")
    ax.set_xlim(0, 115)
    ax.set_xlabel("通过率（%）", fontsize=10)
    ax.set_title("不同集合：压力测试暴露短板", fontsize=12, weight="bold", color=NAVY, loc="left")
    style(ax)
    fig.suptitle("评测结果：模板题不是全部，压力集首跑只有 60%", fontsize=14, weight="bold", color=NAVY, x=0.02, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(OUT / "图5_评测通过率.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    flow()
    attribution()
    sla()
    policy()
    evaluation()
    print("charts written", [p.name for p in sorted(OUT.glob("图*.png"))])


if __name__ == "__main__":
    main()
