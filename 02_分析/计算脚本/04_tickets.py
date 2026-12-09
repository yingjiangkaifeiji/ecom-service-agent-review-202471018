# 202471018 潘彦孜
"""工单侧分析：去重后口径、政策版本比较、SLA 双口径与 4 张裁定卡。"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "01_数据" / "清洗后数据"
MID = ROOT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)


def main() -> None:
    t = pd.read_csv(CLEAN / "tickets_clean.csv", encoding="utf-8-sig", parse_dates=["create_date"])
    t["first_breach"] = t["first_response_h"] > t["sla_hours"]
    t["resolve_breach"] = t["resolve_h"] > t["sla_hours"]
    t["first_breach_pct"] = t["first_breach"].astype(int)
    t["resolve_breach_pct"] = t["resolve_breach"].astype(int)

    issue = (
        t.groupby("issue_type")
        .agg(
            n=("ticket_id", "size"),
            first_mean=("first_response_h", "mean"),
            resolve_mean=("resolve_h", "mean"),
            sla_hours=("sla_hours", "first"),
            first_breach=("first_breach", "mean"),
            resolve_breach=("resolve_breach", "mean"),
            escalated=("escalated", lambda s: s.eq("是").mean()),
            csat_mean=("csat", "mean"),
            csat_missing=("csat", lambda s: s.isna().mean()),
        )
        .reset_index()
    )
    for c in ["first_mean", "resolve_mean", "first_breach", "resolve_breach", "escalated", "csat_missing"]:
        issue[c] = (issue[c] * (100 if c.endswith("breach") or c in {"escalated", "csat_missing"} else 1)).round(2)
    issue.to_csv(MID / "问题类型_工时与SLA.csv", index=False, encoding="utf-8-sig")

    channel = (
        t.groupby("channel")
        .agg(
            n=("ticket_id", "size"),
            first_mean=("first_response_h", "mean"),
            resolve_mean=("resolve_h", "mean"),
            first_breach=("first_breach", "mean"),
            resolve_breach=("resolve_breach", "mean"),
            escalated=("escalated", lambda s: s.eq("是").mean()),
            csat_mean=("csat", "mean"),
        )
        .reset_index()
    )
    for c in ["first_mean", "resolve_mean", "first_breach", "resolve_breach", "escalated"]:
        channel[c] = (channel[c] * (100 if c.endswith("breach") or c == "escalated" else 1)).round(2)
    channel.to_csv(MID / "渠道_工时与超时.csv", index=False, encoding="utf-8-sig")

    version = (
        t.groupby("version")
        .agg(
            n=("ticket_id", "size"),
            after_sales=("issue_type", lambda s: s.eq("售后").mean()),
            logistics=("issue_type", lambda s: s.eq("物流").mean()),
            first_breach=("first_breach", "mean"),
            resolve_breach=("resolve_breach", "mean"),
            escalated=("escalated", lambda s: s.eq("是").mean()),
            csat_mean=("csat", "mean"),
            csat_missing=("csat", lambda s: s.isna().mean()),
        )
        .reset_index()
    )
    for c in ["after_sales", "logistics", "first_breach", "resolve_breach", "escalated", "csat_missing"]:
        version[c] = (version[c] * 100).round(2)
    version.to_csv(MID / "政策版本_工单指标.csv", index=False, encoding="utf-8-sig")

    month = (
        t.groupby("month")
        .agg(
            n=("ticket_id", "size"),
            first_breach=("first_breach", "mean"),
            resolve_breach=("resolve_breach", "mean"),
            after_sales=("issue_type", lambda s: s.eq("售后").mean()),
        )
        .reset_index()
    )
    for c in ["first_breach", "resolve_breach", "after_sales"]:
        month[c] = (month[c] * 100).round(2)
    month.to_csv(MID / "月度_工单指标.csv", index=False, encoding="utf-8-sig")

    cards = []
    card_specs = [
        ("T01374", "2026-03-01", "售后", "v1", "落在 v1 生效区间（2025-06-01—2026-03-31）。", "v1 无理由退货 7 天、换货 15 天；v2 分别延至 15/30 天。", "若按 v2 回答，会把 7 天窗口说成 15 天，构成超政策承诺。"),
        ("T01483", "2026-03-24", "物流", "v1", "落在 v1 区间。解决 69.3 小时，未超过 v1 的 72 小时赔付门槛。", "v2 门槛 48 小时、比例 8%；同一时长在 v2 下已应赔付。", "误用 v2 会把本不该赔的边界单判成应赔，单笔多赔 8%。"),
        ("T01682", "2026-05-02", "物流", "v2", "落在 v2 区间（2026-04-01—2026-11-30）。解决 65.6 小时，超过 48 小时门槛。", "v1 门槛 72 小时、比例 5%；v2 为 48 小时、8%。", "按 v1 会拒赔；按 v2 应主动赔 8%，这是最直接的口径差。"),
        ("T01695", "2026-05-04", "售后", "v2", "落在 v2 区间。", "v1 无理由退货 7 天；v2 为 15 天。", "同一退货请求，按 v1 可能已过窗口，按 v2 仍在窗口内。"),
    ]
    for tid, date, typ, ver, basis, diff, impact in card_specs:
        row = t[t["ticket_id"] == tid].iloc[0]
        cards.append({
            "ticket_id": tid,
            "create_date": date,
            "issue_type": typ,
            "channel": row["channel"],
            "first_response_h": row["first_response_h"],
            "resolve_h": row["resolve_h"],
            "sla_hours": row["sla_hours"],
            "csat": "" if pd.isna(row["csat"]) else row["csat"],
            "applicable_version": ver,
            "basis": basis,
            "old_new_difference": diff,
            "impact": impact,
        })
    pd.DataFrame(cards).to_csv(MID / "政策版本裁定卡.csv", index=False, encoding="utf-8-sig")

    # 一致性检查：标签与解决时长完全一致
    label_match = bool(((t["sla_breach"].eq("是")) == t["resolve_breach"]).all())
    summary = {
        "ticket_rows": int(len(t)),
        "duplicate_rows_removed": 3,
        "first_breach_rows": int(t["first_breach"].sum()),
        "first_breach_pct": round(float(t["first_breach"].mean()) * 100, 2),
        "resolve_breach_rows": int(t["resolve_breach"].sum()),
        "resolve_breach_pct": round(float(t["resolve_breach"].mean()) * 100, 2),
        "sla_label_match_resolve": label_match,
        "csat_missing_pct": round(float(t["csat"].isna().mean()) * 100, 2),
        "v1_rows": int((t["version"] == "v1").sum()),
        "v2_rows": int((t["version"] == "v2").sum()),
        "v1": version[version["version"] == "v1"].iloc[0].to_dict(),
        "v2": version[version["version"] == "v2"].iloc[0].to_dict(),
        "issue_types": issue.to_dict(orient="records"),
        "channels": channel.to_dict(orient="records"),
        "version_cards": cards,
    }
    (MID / "tickets_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
