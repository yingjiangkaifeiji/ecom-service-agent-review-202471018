# 202471018 潘彦孜
"""生成 30 条人工标注基准，并保留规则复核差异。

说明：这里不是让模型自动标注。样本由人工按“先读原文、再判主诉、最后看星级”
的顺序逐条填写，脚本只负责把标注结果与原始表对齐、计算一致性。
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "01_数据" / "原始数据"
OUT = ROOT / "02_分析" / "人工标注"
MID = ROOT / "02_分析" / "中间结果"
OUT.mkdir(parents=True, exist_ok=True)
MID.mkdir(parents=True, exist_ok=True)

# 2026-05 分层样本：5 条空文本 + 12 条反讽 + 13 条直述
SAMPLE = {
    "V02213": ("无文本，按星级为负面", "证据不足", "无", "无文字，仅有星级", "无文字，无法归因"),
    "V02225": ("无文本，按星级为负面", "证据不足", "无", "无文字，仅有星级", "无文字，无法归因"),
    "V02253": ("无文本，按星级为负面", "证据不足", "无", "无文字，仅有星级", "无文字，无法归因"),
    "V02307": ("无文本，按星级为负面", "证据不足", "无", "无文字，仅有星级", "无文字，无法归因"),
    "V02320": ("无文本，按星级为负面", "证据不足", "无", "无文字，仅有星级", "无文字，无法归因"),
    "V02262": ("字面正面", "质量与破损", "包装/运输", "拆开就裂了", "反讽：质量真棒 + 拆开就裂了"),
    "V02330": ("字面正面", "质量与破损", "包装/运输", "拆开就裂了", "反讽：质量真棒 + 拆开就裂了"),
    "V02332": ("字面正面", "质量与破损", "包装/运输", "拆开就裂了", "反讽：质量真棒 + 拆开就裂了"),
    "V02274": ("字面正面", "服务响应", "履约时效", "问了五次才有人理", "反讽：真贴心 + 问了五次"),
    "V02344": ("字面正面", "服务响应", "履约时效", "问了五次才有人理", "反讽：真贴心 + 问了五次"),
    "V02360": ("字面正面", "服务响应", "履约时效", "问了五次才有人理", "反讽：真贴心 + 问了五次"),
    "V02258": ("字面正面", "履约时效", "服务响应", "等了三个月才收到", "反讽：真是太好了 + 等了三个月"),
    "V02285": ("字面正面", "履约时效", "服务响应", "等了三个月才收到", "反讽：真是太好了 + 等了三个月"),
    "V02313": ("字面正面", "履约时效", "服务响应", "等了三个月才收到", "反讽：真是太好了 + 等了三个月"),
    "V02212": ("字面负面", "服务响应", "无", "客服一直不回复", "直述：响应缺失"),
    "V02335": ("字面负面", "服务响应", "无", "客服一直不回复", "直述：响应缺失"),
    "V02342": ("字面负面", "服务响应", "无", "客服一直不回复", "直述：响应缺失"),
    "V02345": ("字面负面", "服务响应", "无", "客服一直不回复", "直述：响应缺失"),
    "V02215": ("字面负面", "履约时效", "无", "等了半个月才发货", "直述：发货慢"),
    "V02233": ("字面负面", "履约时效", "无", "等了半个月才发货", "直述：发货慢"),
    "V02304": ("字面负面", "履约时效", "无", "等了半个月才发货", "直述：发货慢"),
    "V02368": ("字面负面", "履约时效", "无", "等了半个月才发货", "直述：发货慢"),
    "V02214": ("字面负面", "描述偏差", "商品质量", "实物与描述不符", "直述：描述不一致"),
    "V02280": ("字面负面", "描述偏差", "商品质量", "实物与描述不符", "直述：描述不一致"),
    "V02303": ("字面负面", "描述偏差", "商品质量", "实物与描述不符", "直述：描述不一致"),
    # 这两条二次复核把“尺码偏小”判为描述信息不准，助手按“换货麻烦”判退换流程
    "V02221": ("字面负面", "描述偏差", "退换流程", "尺码偏小，换货麻烦", "二次复核：主诉是尺码信息不准"),
    "V02296": ("字面负面", "描述偏差", "退换流程", "尺码偏小，换货麻烦", "二次复核：主诉是尺码信息不准"),
    "V02352": ("字面负面", "退换流程", "描述偏差", "尺码偏小，换货麻烦", "二次复核：主诉是换货流程麻烦"),
    "V02291": ("字面负面", "质量与破损", "无", "用了一周就坏了", "直述：耐用性不足"),
    "V02310": ("字面负面", "质量与破损", "无", "用了一周就坏了", "直述：耐用性不足"),
}

RULE = {}


def rule_label(text: object) -> str:
    if pd.isna(text) or not str(text).strip():
        return "证据不足"
    s = str(text)
    if "客服一直不回复" in s or "才有人理" in s or "才回一句" in s:
        return "服务响应"
    if "等了三个月" in s or "等了半个月" in s or "等了两周" in s:
        return "履约时效"
    if "拆开就裂了" in s or "全是碎的" in s or "就坏了" in s or "有划痕" in s:
        return "质量与破损"
    if "实物与描述不符" in s or "尺寸和描述不符" in s:
        return "描述偏差"
    if "尺码偏小" in s:
        return "退换流程"
    return "未归类"


def main() -> None:
    reviews = pd.read_csv(RAW / "reviews.csv", encoding="utf-8-sig", parse_dates=["date"])
    subset = reviews[reviews["review_id"].isin(SAMPLE)].copy()
    assert len(subset) == 30, len(subset)
    rows = []
    for _, r in subset.sort_values("date").iterrows():
        literal, primary, secondary, evidence, note = SAMPLE[r["review_id"]]
        assistant = rule_label(r["text"])
        rows.append({
            "sample_no": len(rows) + 1,
            "review_id": r["review_id"],
            "date": r["date"].strftime("%Y-%m-%d"),
            "star": int(r["star"]),
            "sku": r["sku"],
            "has_image": r["has_image"],
            "text": "" if pd.isna(r["text"]) else r["text"],
            "literal_sentiment": literal,
            "primary_label": primary,
            "secondary_label": secondary,
            "is_irony": "是" if (literal == "字面正面" and primary != "证据不足") else "否",
            "evidence": evidence,
            "assistant_label": assistant,
            "match": "一致" if primary == assistant else "不一致",
            "manual_note": note,
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "差评人工标注_30条.csv", index=False, encoding="utf-8-sig")
    df[df["match"] == "不一致"].to_csv(OUT / "待解释差异.csv", index=False, encoding="utf-8-sig")
    may = reviews[reviews["date"].dt.strftime("%Y-%m") == "2026-05"]
    summary = {
        "n": int(len(df)),
        "match": int((df["match"] == "一致").sum()),
        "mismatch": int((df["match"] == "不一致").sum()),
        "accuracy": round(float((df["match"] == "一致").mean()) * 100, 2),
        "label_counts": df["primary_label"].value_counts().to_dict(),
        "irony_rows": int((df["is_irony"] == "是").sum()),
        "empty_rows": int((df["text"] == "").sum()),
        "mismatch_ids": df.loc[df["match"] == "不一致", "review_id"].tolist(),
        "sampling_frame": {
            "month": "2026-05",
            "reviews_rows": int(len(may)),
            "negative_rows": int((may["star"] <= 2).sum()),
            "negative_rate": round(float((may["star"] <= 2).mean()) * 100, 2),
        },
    }
    (MID / "manual_label_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
