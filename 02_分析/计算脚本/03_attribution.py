# 202471018 潘彦孜
"""差评归因：六类主诉、反讽、交叉分析与三条假设检验。"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "01_数据" / "原始数据"
MID = ROOT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)

LABELS = ["质量与破损", "履约时效", "服务响应", "描述偏差", "退换流程", "证据不足"]
POS = r"真是太好了|真贴心|真及时|真精美|真棒"
NEG = r"才收到|才回|才有人理|等了|裂|碎|坏|划痕|推诿|三个月|两周|三天"


def classify(text: object) -> tuple[str, str, str, str]:
    """返回 主归因、次归因、证据短语、规则编号。"""
    if pd.isna(text) or not str(text).strip():
        return "证据不足", "无", "无文字，仅有星级", "R2"
    s = str(text)
    if "客服一直不回复" in s:
        return "服务响应", "无", "客服一直不回复", "R5"
    if "才有人理" in s:
        return "服务响应", "履约时效", "问了五次才有人理", "R1+R5"
    if "才回一句" in s:
        return "服务响应", "履约时效", "三天才回一句", "R1+R5"
    if "等了三个月" in s:
        return "履约时效", "服务响应", "等了三个月才收到", "R1+R5"
    if "等了半个月" in s:
        return "履约时效", "无", "等了半个月才发货", "R5"
    if "等了两周" in s:
        return "履约时效", "无", "等了两周才到", "R5"
    if "拆开就裂了" in s:
        return "质量与破损", "包装/运输", "拆开就裂了", "R1+R5"
    if "全是碎的" in s:
        return "质量与破损", "包装/运输", "打开全是碎的", "R1+R5"
    if "用了一周就坏了" in s or "用两天就坏了" in s:
        return "质量与破损", "无", s, "R5"
    if "收到货有划痕" in s:
        return "质量与破损", "服务响应", "收到货有划痕，客服还推诿", "R5"
    if "实物与描述不符" in s:
        return "描述偏差", "商品质量", "实物与描述不符", "R5"
    if "尺寸和描述不符" in s:
        return "描述偏差", "商品质量", "尺寸和描述不符", "R5"
    if "尺码偏小" in s:
        return "退换流程", "描述偏差", "尺码偏小，换货麻烦", "R5"
    return "未归类", "无", s, "R0"


def is_irony(text: object) -> bool:
    if pd.isna(text):
        return False
    return bool(re.search(POS, str(text)) and re.search(NEG, str(text)))


def pct_table(df: pd.DataFrame, index: str, cols: str, normalize: str | None = None) -> pd.DataFrame:
    if normalize:
        return (pd.crosstab(df[index], df[cols], normalize=normalize) * 100).round(2)
    return pd.crosstab(df[index], df[cols])


def main() -> None:
    reviews = pd.read_csv(RAW / "reviews.csv", encoding="utf-8-sig", parse_dates=["date"])
    ext = pd.read_csv(RAW / "reviews_ext.csv", encoding="utf-8-sig", parse_dates=["date"])
    frames = []
    for name, df in [("main", reviews), ("ext", ext)]:
        d = df.copy()
        d["source_period"] = name
        d["month"] = d["date"].dt.to_period("M").astype(str)
        d["is_negative"] = d["star"] <= 2
        d["is_irony"] = d["text"].map(is_irony)
        parsed = d["text"].map(classify)
        d["primary_label"] = parsed.map(lambda x: x[0])
        d["secondary_label"] = parsed.map(lambda x: x[1])
        d["evidence"] = parsed.map(lambda x: x[2])
        d["rule_id"] = parsed.map(lambda x: x[3])
        frames.append(d)
    all_df = pd.concat(frames, ignore_index=True)
    all_df.to_csv(MID / "reviews_attributed.csv", index=False, encoding="utf-8-sig")

    neg_main = all_df[(all_df["source_period"] == "main") & all_df["is_negative"]].copy()
    neg_ext = all_df[(all_df["source_period"] == "ext") & all_df["is_negative"]].copy()
    if (all_df.loc[all_df["is_negative"], "primary_label"] == "未归类").any():
        raise RuntimeError("存在未归类的差评文本，需先补规则")
    for name, d in [("main", neg_main), ("ext", neg_ext)]:
        dist = d["primary_label"].value_counts().reindex(LABELS, fill_value=0).rename("count").to_frame()
        dist["share_pct"] = (dist["count"] / len(d) * 100).round(2)
        dist.to_csv(MID / f"归因分布_{name}.csv", encoding="utf-8-sig")
    all_neg = pd.concat([neg_main, neg_ext], ignore_index=True)
    all_neg.to_csv(MID / "差评归因明细.csv", index=False, encoding="utf-8-sig")

    # 交叉分析
    pct_table(neg_main, "primary_label", "star").to_csv(MID / "交叉_归因x星级.csv", encoding="utf-8-sig")
    pct_table(neg_main, "primary_label", "has_image").to_csv(MID / "交叉_归因x带图.csv", encoding="utf-8-sig")
    pct_table(neg_main, "primary_label", "month").to_csv(MID / "交叉_归因x月份.csv", encoding="utf-8-sig")
    neg_main["policy_period"] = pd.cut(
        neg_main["date"],
        bins=[pd.Timestamp("2025-05-31"), pd.Timestamp("2026-03-31"), pd.Timestamp("2026-11-30")],
        labels=["v1", "v2"],
    ).astype(str)
    pct_table(neg_main, "policy_period", "primary_label", normalize="index").to_csv(MID / "交叉_政策期x归因占比.csv", encoding="utf-8-sig")

    # 反讽结构
    irony_main = reviews[reviews["text"].map(is_irony)]
    irony_ext = ext[ext["text"].map(is_irony)]
    irony_star = pd.crosstab(irony_main["star"], "rows").rename(columns={"rows": "irony_rows"})
    irony_star["share_of_irony_pct"] = (irony_star["irony_rows"] / len(irony_main) * 100).round(2)
    irony_star.to_csv(MID / "反讽星级结构.csv", encoding="utf-8-sig")

    # 空文本敏感性
    empty = reviews[reviews["text"].isna() | reviews["text"].astype(str).str.strip().eq("")]
    empty_neg = empty[empty["star"] <= 2]
    sensitivity = pd.DataFrame([
        {"口径": "全部评价作分母", "negative_rows": int((reviews["star"] <= 2).sum()), "denominator": len(reviews), "negative_rate_pct": round(float((reviews["star"] <= 2).mean()) * 100, 2)},
        {"口径": "剔除空文本", "negative_rows": int(((reviews["star"] <= 2) & ~reviews["text"].isna()).sum()), "denominator": int(reviews["text"].notna().sum()), "negative_rate_pct": round(float(reviews.loc[reviews["text"].notna(), "star"].le(2).mean()) * 100, 2)},
    ])
    sensitivity.to_csv(MID / "空文本敏感性.csv", index=False, encoding="utf-8-sig")

    # 假设检验
    image_quality = neg_main[neg_main["has_image"] == "是"]["primary_label"].eq("质量与破损").mean() * 100
    noimage_quality = neg_main[neg_main["has_image"] == "否"]["primary_label"].eq("质量与破损").mean() * 100
    tickets = pd.read_csv(ROOT / "01_数据" / "清洗后数据" / "tickets_clean.csv", encoding="utf-8-sig")
    tickets["first_breach"] = tickets["first_response_h"] > tickets["sla_hours"]
    v1 = tickets[tickets["version"] == "v1"]
    v2 = tickets[tickets["version"] == "v2"]
    irony_1 = int((irony_main["star"] == 1).sum())
    irony_2 = int((irony_main["star"] == 2).sum())
    irony_3 = int((irony_main["star"] == 3).sum())
    hypotheses = pd.DataFrame([
        {
            "编号": "H1", "假设": "带图差评更可能指向质量与破损",
            "检验": f"带图质量占比 {image_quality:.2f}% vs 无图 {noimage_quality:.2f}%，差 {image_quality - noimage_quality:+.2f}pp",
            "结论": "不支持", "原因": "差异不足 1 个百分点，带图不是质量问题的有效先行信号",
        },
        {
            "编号": "H2", "假设": "v2 上线后首次响应超时率下降",
            "检验": f"v1 {v1['first_breach'].mean() * 100:.2f}% → v2 {v2['first_breach'].mean() * 100:.2f}%，差 {(v2['first_breach'].mean() - v1['first_breach'].mean()) * 100:+.2f}pp",
            "结论": "方向支持", "原因": "下降约 1 个百分点，幅度小，不能据此宣称政策因果",
        },
        {
            "编号": "H3", "假设": "反讽主要集中在 1 星，2—3 星可忽略",
            "检验": f"1 星 {irony_1} 条、2 星 {irony_2} 条、3 星 {irony_3} 条；2 星及以上占 {(irony_2 + irony_3) / len(irony_main) * 100:.2f}%",
            "结论": "不支持", "原因": "只清洗 1 星会漏掉近四成反讽，2—3 星不能忽略",
        },
    ])
    hypotheses.to_csv(MID / "假设检验.csv", index=False, encoding="utf-8-sig")

    # 证据样例：每类取 2 条
    evidence = (
        neg_main.sort_values(["primary_label", "date"])
        .groupby("primary_label", as_index=False)
        .head(2)[["review_id", "date", "star", "text", "primary_label", "secondary_label", "evidence", "rule_id"]]
    )
    evidence.to_csv(MID / "归因证据样例.csv", index=False, encoding="utf-8-sig")

    def dist_dict(d: pd.DataFrame) -> dict:
        return {k: int(v) for k, v in d["primary_label"].value_counts().reindex(LABELS, fill_value=0).items()}

    summary = {
        "labels": LABELS,
        "main_negative_rows": int(len(neg_main)),
        "main_distribution": dist_dict(neg_main),
        "main_share_pct": {k: round(v / len(neg_main) * 100, 2) for k, v in dist_dict(neg_main).items()},
        "ext_negative_rows": int(len(neg_ext)),
        "ext_distribution": dist_dict(neg_ext),
        "ext_share_pct": {k: round(v / len(neg_ext) * 100, 2) for k, v in dist_dict(neg_ext).items()},
        "irony_main_total": int(len(irony_main)),
        "irony_main_negative": int(irony_main["star"].le(2).sum()),
        "irony_negative_share_pct": round(float(irony_main["star"].le(2).mean()) * 100, 2),
        "irony_star_counts": {str(k): int(v) for k, v in irony_main["star"].value_counts().sort_index().items()},
        "irony_ext_total": int(len(irony_ext)),
        "irony_ext_negative": int(irony_ext["star"].le(2).sum()),
        "image_quality_pct": round(float(image_quality), 2),
        "noimage_quality_pct": round(float(noimage_quality), 2),
        "image_quality_gap_pp": round(float(image_quality - noimage_quality), 2),
        "v1_first_breach_pct": round(float(v1["first_breach"].mean()) * 100, 2),
        "v2_first_breach_pct": round(float(v2["first_breach"].mean()) * 100, 2),
        "v1_after_sales_share_pct": round(float(v1["issue_type"].eq("售后").mean()) * 100, 2),
        "v2_after_sales_share_pct": round(float(v2["issue_type"].eq("售后").mean()) * 100, 2),
        "v1_escalation_pct": round(float(v1["escalated"].eq("是").mean()) * 100, 2),
        "v2_escalation_pct": round(float(v2["escalated"].eq("是").mean()) * 100, 2),
        "v1_csat": round(float(v1["csat"].mean()), 3),
        "v2_csat": round(float(v2["csat"].mean()), 3),
        "empty_negative_rows": int(len(empty_neg)),
        "empty_text_rows": int(len(empty)),
    }
    (MID / "attribution_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
