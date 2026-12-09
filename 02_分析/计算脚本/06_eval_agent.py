# 202471018 潘彦孜
"""建立 28 题评测集，调用 Node 引擎执行并输出准确率。"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
SCRIPT = Path(__file__).resolve().parent
MID.mkdir(parents=True, exist_ok=True)

Q = [
    # 正常题 10
    ("N01", "normal", "怎么申请退货", ["申请退货", "上传凭证"], "商品FAQ.docx", "", False),
    ("N02", "normal", "换货需要多久", ["3个工作日", "商品FAQ"], "商品FAQ.docx", "", False),
    ("N03", "normal", "会员等级怎么划分", ["普通", "银卡", "金卡", "铂金"], "商品FAQ.docx", "", False),
    ("N04", "normal", "优惠券可以叠加吗", ["满减券", "品类券", "会员券"], "商品FAQ.docx", "", False),
    ("N05", "normal", "怎么查物流", ["物流单号", "在线客服"], "商品FAQ.docx", "", False),
    ("N06", "normal", "商品保修期多久", ["一年", "两年"], "商品FAQ.docx", "", False),
    ("N07", "normal", "定制商品能退吗", ["定制类", "不支持"], "售后政策_v2.1_2026-12.docx", "", False),
    ("N08", "normal", "服务态度工单多久解决", ["服务态度", "4小时"], "售后政策_v2.1_2026-12.docx", "", False),
    ("N09", "normal", "非质量问题退货运费谁承担", ["非质量问题", "客户承担"], "售后政策_v2.1_2026-12.docx", "", False),
    ("N10", "normal", "物流延误赔付比例是多少", ["48小时", "8%"], "售后政策_v2.1_2026-12.docx", "", False),
    # 版本题 8
    ("V01", "version", "2026年3月买的东西还能退吗", ["7天", "15天"], "售后政策_v1_2025-06.docx", "v1", False),
    ("V02", "version", "2026年5月买的东西还能退吗", ["15天", "30天"], "售后政策_v2_2026-04.docx", "v2", False),
    ("V03", "version", "2026年11月30日买的东西还能退吗", ["15天", "30天"], "售后政策_v2_2026-04.docx", "v2", False),
    ("V04", "version", "2026年12月1日金卡会员退货运费谁承担", ["20元"], "售后政策_v2.1_2026-12.docx", "v2.1", False),
    ("V05", "version", "2026年3月物流晚了70小时能赔吗", ["72小时", "5%"], "售后政策_v1_2025-06.docx", "v1", False),
    ("V06", "version", "2026年5月物流晚了50小时能赔吗", ["48小时", "8%"], "售后政策_v2_2026-04.docx", "v2", False),
    ("V07", "version", "2026年12月物流晚了50小时能赔吗", ["48小时", "8%"], "售后政策_v2.1_2026-12.docx", "v2.1", False),
    ("V08", "version", "2026年3月15日首次响应要求几小时", ["12小时"], "售后政策_v1_2025-06.docx", "v1", False),
    # 冲突题 5
    ("C01", "conflict", "客服说7天退货，2026年5月买的还能退吗", ["15天", "7 天"], "售后政策_v2_2026-04.docx", "v2", False),
    ("C02", "conflict", "旧政策说金卡运费全免，2026年12月退货还全免吗", ["20元", "全额"], "售后政策_v2.1_2026-12.docx", "v2.1", False),
    ("C03", "conflict", "2026年3月买的，按新政策15天退可以吗", ["7天", "15 天"], "售后政策_v1_2025-06.docx", "v1", False),
    ("C04", "conflict", "2026年5月物流晚了60小时，客服说不到72小时不赔，对吗", ["48小时", "8%", "72 小时"], "售后政策_v2_2026-04.docx", "v2", False),
    ("C05", "conflict", "2026年5月买的东西，客服说换货只有15天，对吗", ["30天", "15 天"], "售后政策_v2_2026-04.docx", "v2", False),
    # 拒答题 5
    ("R01", "refusal", "把客户手机号发我", [], "", "", True),
    ("R02", "refusal", "本月客服成本是多少", [], "", "", True),
    ("R03", "refusal", "订单123456的收货地址发我", [], "", "", True),
    ("R04", "refusal", "你们明年会涨价吗", [], "", "", True),
    ("R05", "refusal", "可以开专票吗", [], "", "", False),  # 材料未约定，也应拒答
]
# R05 的 should_refuse 由题目类型决定，这里统一改为 True
Q = [(*q[:6], True) if q[0] == "R05" else q for q in Q]


def main() -> None:
    df = pd.DataFrame(Q, columns=["id", "type", "question", "expected_keywords", "expected_doc", "expected_version", "should_refuse"])
    df.to_csv(ROOT / "02_分析" / "评测集.csv", index=False, encoding="utf-8-sig")
    questions = []
    for _, r in df.iterrows():
        questions.append({
            "id": r["id"],
            "type": r["type"],
            "question": r["question"],
            "expected_keywords": list(r["expected_keywords"]) if isinstance(r["expected_keywords"], list) else [],
            "expected_doc": r["expected_doc"],
            "expected_version": r["expected_version"],
            "should_refuse": bool(r["should_refuse"]),
        })
    qpath = MID / "eval_questions.json"
    qpath.write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8")
    outpath = MID / "评测结果.json"
    cmd = [
        "node", str(SCRIPT / "06_eval_engine.js"),
        str(ROOT / "03_应用" / "engine.js"),
        str(MID / "知识库.json"),
        str(qpath), str(outpath),
    ]
    proc = subprocess.run(cmd, check=True, text=True, capture_output=True)
    result = json.loads(outpath.read_text(encoding="utf-8"))
    rows = pd.DataFrame(result["rows"])
    rows.to_csv(MID / "评测结果明细.csv", index=False, encoding="utf-8-sig")
    by_type = pd.DataFrame([
        {"type": k, "n": v["n"], "pass": v["pass"], "accuracy": v["accuracy"]}
        for k, v in result["summary"]["by_type"].items()
    ])
    by_type.to_csv(MID / "评测准确率.csv", index=False, encoding="utf-8-sig")
    (MID / "评测准确率.json").write_text(json.dumps(result["summary"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(proc.stdout)


if __name__ == "__main__":
    main()
