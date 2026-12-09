# 202471018 潘彦孜
"""题目H 数据准备：校验、去重、质量标记与基础统计。

设计原则：
1) 原始 CSV 只读，不在原表上改数；
2) 每条派生记录保留可回溯的 review_id / ticket_id；
3) 质量问题的判定参数集中在文件顶部，改参数即可复现。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "01_数据" / "原始数据"
CLEAN = ROOT / "01_数据" / "清洗后数据"
OUT = ROOT / "02_分析" / "中间结果"
CLEAN.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

# 可调参数
FAKE_WINDOW_HOURS = 48
FAKE_MIN_REVIEWS = 3
FAKE_STAR = 5
POSITIVE_CUES = r"真是太好了|真贴心|真及时|真精美|真棒|质量很好|很好很好"
NEGATIVE_CUES = r"才收到|才回|才有人理|等了|裂|碎|坏|划痕|推诿|三个月|两周|三天"


def read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / name, encoding="utf-8-sig")


def add_ticket_fields(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["create_date"] = pd.to_datetime(df["create_date"])
    df["month"] = df["create_date"].dt.to_period("M").astype(str)
    df["version"] = pd.cut(
        df["create_date"],
        bins=[pd.Timestamp("2025-05-31"), pd.Timestamp("2026-03-31"), pd.Timestamp("2026-11-30")],
        labels=["v1", "v2"],
    ).astype(str)
    df["first_breach"] = df["first_response_h"] > df["sla_hours"]
    df["resolve_breach"] = df["resolve_h"] > df["sla_hours"]
    df["sla_label_match_resolve"] = (df["sla_breach"].eq("是")) == df["resolve_breach"]
    df["csat_missing"] = df["csat"].isna()
    return df


def irony_flag(text: object) -> bool:
    if pd.isna(text):
        return False
    s = str(text)
    return bool(re.search(POSITIVE_CUES, s) and re.search(NEGATIVE_CUES, s))


def add_review_fields(df: pd.DataFrame, source: str) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["source_period"] = source
    df["text_status"] = df["text"].fillna("").str.strip().eq("").map({True: "empty", False: "text"})
    df["text_len"] = df["text"].fillna("").str.len()
    df["is_negative"] = df["star"] <= 2
    df["is_five"] = df["star"] == 5
    df["is_irony"] = df["text"].map(irony_flag)
    df["version"] = pd.cut(
        df["date"],
        bins=[pd.Timestamp("2025-05-31"), pd.Timestamp("2026-03-31"), pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-31")],
        labels=["v1", "v2", "v2.1"],
    ).astype(str)
    return df


def mark_fake_reviews(df: pd.DataFrame) -> pd.Series:
    """同客户 48h 内 >=3 条五星，标记整组为强证据。"""
    flags = pd.Series(False, index=df.index)
    five = df[df["is_five"]].sort_values(["customer_id", "date"])
    for _, g in five.groupby("customer_id"):
        g = g.sort_values("date")
        dates = g["date"].tolist()
        ids = g.index.tolist()
        for i in range(len(g)):
            window = [
                j for j in range(len(g))
                if abs((dates[j] - dates[i]).total_seconds()) <= FAKE_WINDOW_HOURS * 3600
            ]
            if len(window) >= FAKE_MIN_REVIEWS:
                flags.loc[[ids[j] for j in window]] = True
    return flags


def main() -> None:
    tickets_raw = read_csv("tickets.csv")
    reviews_raw = read_csv("reviews.csv")
    ext_raw = read_csv("reviews_ext.csv")

    tickets = add_ticket_fields(tickets_raw)
    duplicate_mask = tickets.duplicated("ticket_id", keep=False)
    duplicates = tickets[duplicate_mask].sort_values("ticket_id").copy()
    tickets_clean = tickets.drop_duplicates("ticket_id", keep="first").copy()

    reviews = add_review_fields(reviews_raw, "main")
    ext = add_review_fields(ext_raw, "ext")
    reviews["fake_flag"] = mark_fake_reviews(reviews)
    ext["fake_flag"] = mark_fake_reviews(ext)
    all_reviews = pd.concat([reviews, ext], ignore_index=True)

    tickets_clean.to_csv(CLEAN / "tickets_clean.csv", index=False, encoding="utf-8-sig")
    tickets.to_csv(CLEAN / "tickets_with_quality_flags.csv", index=False, encoding="utf-8-sig")
    duplicates.to_csv(CLEAN / "duplicate_tickets.csv", index=False, encoding="utf-8-sig")
    reviews.to_csv(CLEAN / "reviews_clean.csv", index=False, encoding="utf-8-sig")
    ext.to_csv(CLEAN / "reviews_ext_clean.csv", index=False, encoding="utf-8-sig")
    all_reviews.to_csv(CLEAN / "reviews_all_clean.csv", index=False, encoding="utf-8-sig")
    reviews[reviews["fake_flag"]].to_csv(CLEAN / "fake_reviews_main.csv", index=False, encoding="utf-8-sig")
    ext[ext["fake_flag"]].to_csv(CLEAN / "fake_reviews_ext.csv", index=False, encoding="utf-8-sig")

    neg = reviews[reviews["is_negative"]]
    neg_ext = ext[ext["is_negative"]]
    star_mean = float(reviews["star"].mean())
    star_mean_ex_fake = float(reviews.loc[~reviews["fake_flag"], "star"].mean())
    summary = {
        "tickets_raw_rows": int(len(tickets_raw)),
        "tickets_clean_rows": int(len(tickets_clean)),
        "duplicate_ticket_rows": int(tickets.duplicated("ticket_id", keep="first").sum()),
        "duplicate_rows_flagged": int(len(duplicates)),
        "duplicate_ticket_ids": sorted(duplicates["ticket_id"].unique().tolist()),
        "ticket_version_counts": tickets_clean["version"].value_counts().to_dict(),
        "first_breach_rows": int(tickets_clean["first_breach"].sum()),
        "first_breach_rate": round(float(tickets_clean["first_breach"].mean()) * 100, 3),
        "resolve_breach_rows": int(tickets_clean["resolve_breach"].sum()),
        "resolve_breach_rate": round(float(tickets_clean["resolve_breach"].mean()) * 100, 3),
        "sla_label_equals_resolve": bool(tickets_clean["sla_label_match_resolve"].all()),
        "csat_missing_rate": round(float(tickets_clean["csat_missing"].mean()) * 100, 2),
        "reviews_rows": int(len(reviews)),
        "reviews_negative_rows": int(len(neg)),
        "reviews_negative_rate": round(float(len(neg) / len(reviews)) * 100, 2),
        "reviews_nonempty_negative_rate": round(float(reviews.loc[reviews["text_status"].eq("text"), "is_negative"].mean()) * 100, 2),
        "empty_text_rows": int((reviews["text_status"] == "empty").sum()),
        "empty_text_rate": round(float((reviews["text_status"] == "empty").mean()) * 100, 2),
        "empty_negative_rows": int((neg["text_status"] == "empty").sum()),
        "irony_rows_all": int(reviews["is_irony"].sum()),
        "irony_rows_negative": int(neg["is_irony"].sum()),
        "irony_negative_rate": round(float(neg["is_irony"].mean()) * 100, 2),
        "irony_3star_rows": int(((reviews["star"] == 3) & reviews["is_irony"]).sum()),
        "fake_rows_main": int(reviews["fake_flag"].sum()),
        "five_star_rows_main": int((reviews["star"] == 5).sum()),
        "fake_five_share": round(float(reviews["fake_flag"].sum() / (reviews["star"] == 5).sum()) * 100, 2),
        "star_mean_main": round(star_mean, 4),
        "star_mean_ex_fake": round(star_mean_ex_fake, 4),
        "ext_rows": int(len(ext)),
        "ext_negative_rows": int(len(neg_ext)),
        "ext_negative_rate": round(float(len(neg_ext) / len(ext)) * 100, 2),
        "ext_empty_rows": int((ext["text_status"] == "empty").sum()),
        "ext_irony_negative_rows": int(neg_ext["is_irony"].sum()),
        "ext_irony_negative_rate": round(float(neg_ext["is_irony"].mean()) * 100, 2),
        "ext_fake_rows": int(ext["fake_flag"].sum()),
        "review_unique_texts": int(reviews["text"].fillna("（空）").nunique()),
        "review_unique_texts_ext": int(ext["text"].fillna("（空）").nunique()),
    }
    (OUT / "quality_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    log = f"""# 清洗日志

- 原始工单 {len(tickets_raw)} 行；按 `ticket_id` 去重后 {len(tickets_clean)} 行；删除重复 {summary['duplicate_ticket_rows']} 行（{', '.join(summary['duplicate_ticket_ids'])}）。
- 工单重复记录字段完全相同，保留首条；删除清单见 `01_数据/清洗后数据/duplicate_tickets.csv`。
- 评价主表 {len(reviews)} 行；2026-12 增量 {len(ext)} 行；空文本主表 {summary['empty_text_rows']} 行（{summary['empty_text_rate']}%），其中差评 {summary['empty_negative_rows']} 行。
- 反讽规则：正向评价词 + 负向结果词；主表命中 {summary['irony_rows_all']} 行，其中 1—2 星 {summary['irony_rows_negative']} 行（{summary['irony_negative_rate']}%），另有 3 星 {summary['irony_3star_rows']} 行。
- 刷单强证据：同一 customer_id、48 小时内、至少 3 条五星；主表命中 {summary['fake_rows_main']} 行，占五星 {summary['fake_five_share']}%；增量命中 {summary['ext_fake_rows']} 行。
- `sla_breach` 与 `resolve_h > sla_hours` 完全一致：{summary['sla_label_equals_resolve']}；首次响应超时 {summary['first_breach_rate']}%，解决超时 {summary['resolve_breach_rate']}%。
- 所有派生字段保留来源行，未覆盖原始字段。
"""
    (ROOT / "01_数据" / "清洗日志.md").write_text(log, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
