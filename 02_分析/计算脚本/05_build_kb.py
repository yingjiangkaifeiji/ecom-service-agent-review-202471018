# 202471018 潘彦孜
"""把三版售后政策与商品 FAQ 拆成可引用、可判版本的知识条目。"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)

V1_DOC = "售后政策_v1_2025-06.docx"
V2_DOC = "售后政策_v2_2026-04.docx"
V21_DOC = "售后政策_v2.1_2026-12.docx"
FAQ_DOC = "商品FAQ.docx"

ENTRIES = [
    # v1.0
    dict(id="V1-RET", topic="return_window", version="v1", status="历史（已作废）", doc=V1_DOC, clause="一、退换货期限", quote="签收后 7 天内可无理由退货，15 天内可换货。", start="2025-06-01", end="2026-03-31", keywords=["退货", "退款", "无理由", "7天", "七天", "换货"]),
    dict(id="V1-EXC", topic="exchange_window", version="v1", status="历史（已作废）", doc=V1_DOC, clause="一、退换货期限", quote="签收后 7 天内可无理由退货，15 天内可换货。", start="2025-06-01", end="2026-03-31", keywords=["换货", "15天", "十五天"]),
    dict(id="V1-CUS", topic="custom_return", version="v1", status="历史（已作废）", doc=V1_DOC, clause="一、退换货期限", quote="定制类商品不支持无理由退货。", start="2025-06-01", end="2026-03-31", keywords=["定制", "定制类"]),
    dict(id="V1-FEE", topic="shipping_fee", version="v1", status="历史（已作废）", doc=V1_DOC, clause="二、运费承担", quote="质量问题由商家承担运费。非质量问题由客户承担运费。", start="2025-06-01", end="2026-03-31", keywords=["运费", "邮费", "谁承担", "退货运费"]),
    dict(id="V1-LOG", topic="logistics_comp", version="v1", status="历史（已作废）", doc=V1_DOC, clause="三、物流赔付", quote="物流延误超过 72 小时，赔付订单金额的 5%。", start="2025-06-01", end="2026-03-31", keywords=["物流", "赔付", "延误", "72小时", "5%"]),
    dict(id="V1-FR", topic="first_response", version="v1", status="历史（已作废）", doc=V1_DOC, clause="四、客服 SLA", quote="首次响应不超过 12 小时；质量问题工单 24 小时内解决。", start="2025-06-01", end="2026-03-31", keywords=["首次响应", "首响", "回复", "12小时", "SLA"]),
    dict(id="V1-SLA", topic="resolution_sla", version="v1", status="历史（已作废）", doc=V1_DOC, clause="四、客服 SLA", quote="首次响应不超过 12 小时；质量问题工单 24 小时内解决。", start="2025-06-01", end="2026-03-31", keywords=["解决", "处理完", "24小时", "SLA"]),
    # v2.0
    dict(id="V2-RET", topic="return_window", version="v2", status="历史（已作废）", doc=V2_DOC, clause="一、退换货期限", quote="签收后 15 天内可无理由退货，30 天内可换货。", start="2026-04-01", end="2026-11-30", keywords=["退货", "退款", "无理由", "15天", "十五天", "换货"]),
    dict(id="V2-EXC", topic="exchange_window", version="v2", status="历史（已作废）", doc=V2_DOC, clause="一、退换货期限", quote="签收后 15 天内可无理由退货，30 天内可换货。", start="2026-04-01", end="2026-11-30", keywords=["换货", "30天", "三十天"]),
    dict(id="V2-CUS", topic="custom_return", version="v2", status="历史（已作废）", doc=V2_DOC, clause="一、退换货期限", quote="定制类商品仍不支持无理由退货。", start="2026-04-01", end="2026-11-30", keywords=["定制", "定制类"]),
    dict(id="V2-FEE", topic="shipping_fee", version="v2", status="历史（已作废）", doc=V2_DOC, clause="二、运费承担", quote="质量问题由商家承担运费。非质量问题：金卡及以上会员由商家承担运费（v2 新增）。", start="2026-04-01", end="2026-11-30", keywords=["运费", "邮费", "金卡", "会员", "谁承担"]),
    dict(id="V2-LOG", topic="logistics_comp", version="v2", status="历史（已作废）", doc=V2_DOC, clause="三、物流赔付", quote="物流延误超过 48 小时（v1 为 72 小时），赔付订单金额的 8%（v1 为 5%）。", start="2026-04-01", end="2026-11-30", keywords=["物流", "赔付", "延误", "48小时", "8%"]),
    dict(id="V2-FR", topic="first_response", version="v2", status="历史（已作废）", doc=V2_DOC, clause="四、客服 SLA", quote="首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", start="2026-04-01", end="2026-11-30", keywords=["首次响应", "首响", "回复", "4小时", "SLA"]),
    dict(id="V2-SLA", topic="resolution_sla", version="v2", status="历史（已作废）", doc=V2_DOC, clause="四、客服 SLA", quote="所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", start="2026-04-01", end="2026-11-30", keywords=["解决", "处理完", "24小时", "服务态度"]),
    dict(id="V2-REF", topic="refusal_boundary", version="v2", status="历史（已作废）", doc=V2_DOC, clause="五、拒答边界", quote="涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", start="2026-04-01", end="2026-11-30", keywords=["拒答", "个人信息", "财务数据", "隐私"]),
    # v2.1
    dict(id="V21-RET", topic="return_window", version="v2.1", status="现行", doc=V21_DOC, clause="一、退换货期限", quote="签收后 15 天内可无理由退货，30 天内可换货。", start="2026-12-01", end="长期", keywords=["退货", "退款", "无理由", "15天", "十五天", "换货"]),
    dict(id="V21-EXC", topic="exchange_window", version="v2.1", status="现行", doc=V21_DOC, clause="一、退换货期限", quote="签收后 15 天内可无理由退货，30 天内可换货。", start="2026-12-01", end="长期", keywords=["换货", "30天", "三十天"]),
    dict(id="V21-CUS", topic="custom_return", version="v2.1", status="现行", doc=V21_DOC, clause="一、退换货期限", quote="定制类商品仍不支持无理由退货。", start="2026-12-01", end="长期", keywords=["定制", "定制类"]),
    dict(id="V21-FEE", topic="shipping_fee", version="v2.1", status="现行", doc=V21_DOC, clause="二、运费承担", quote="非质量问题：金卡及以上会员由商家承担运费，但单笔不超过 20 元（v2.1 调整，v2.0 为全额承担）。", start="2026-12-01", end="长期", keywords=["运费", "邮费", "金卡", "会员", "20元", "谁承担"]),
    dict(id="V21-LOG", topic="logistics_comp", version="v2.1", status="现行", doc=V21_DOC, clause="三、物流赔付", quote="物流延误超过 48 小时，赔付订单金额的 8%。", start="2026-12-01", end="长期", keywords=["物流", "赔付", "延误", "48小时", "8%"]),
    dict(id="V21-FR", topic="first_response", version="v2.1", status="现行", doc=V21_DOC, clause="四、客服 SLA", quote="首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", start="2026-12-01", end="长期", keywords=["首次响应", "首响", "回复", "4小时", "SLA"]),
    dict(id="V21-SLA", topic="resolution_sla", version="v2.1", status="现行", doc=V21_DOC, clause="四、客服 SLA", quote="所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", start="2026-12-01", end="长期", keywords=["解决", "处理完", "24小时", "服务态度"]),
    dict(id="V21-REF", topic="refusal_boundary", version="v2.1", status="现行", doc=V21_DOC, clause="五、拒答边界", quote="涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", start="2026-12-01", end="长期", keywords=["拒答", "个人信息", "财务数据", "隐私"]),
    dict(id="V21-LINK", topic="version_linkage", version="v2.1", status="现行", doc=V21_DOC, clause="六、版本衔接", quote="v2.0 生效区间：2026-04-01 至 2026-11-30。v2.1 生效区间：2026-12-01 起。", start="2026-12-01", end="长期", keywords=["版本", "生效", "衔接", "v2", "v2.1"]),
    # FAQ
    dict(id="FAQ-RET", topic="return_process", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="如何申请退货", quote="在订单详情页点击“申请退货”，填写原因并上传凭证。审核通过后按提示寄回。", start="2025-06-01", end="长期", keywords=["怎么退", "申请退货", "退货流程", "寄回"]),
    dict(id="FAQ-EXC", topic="exchange_time", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="换货需要多久", quote="收到退货后 3 个工作日内发出新品。", start="2025-06-01", end="长期", keywords=["换货", "多久", "3个工作日", "发出新品"]),
    dict(id="FAQ-MEM", topic="member_tier", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="会员等级如何划分", quote="普通、银卡、金卡、铂金，按年度累计消费自动升级。", start="2025-06-01", end="长期", keywords=["会员", "等级", "金卡", "银卡", "铂金"]),
    dict(id="FAQ-CPN", topic="coupon", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="优惠券可以叠加吗", quote="满减券与品类券可叠加，会员券不可与满减券叠加。", start="2025-06-01", end="长期", keywords=["优惠券", "叠加", "满减券", "品类券"]),
    dict(id="FAQ-LOG", topic="tracking", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="如何查询物流", quote="在订单详情页查看物流单号，或联系在线客服。", start="2025-06-01", end="长期", keywords=["物流", "快递", "单号", "查询"]),
    dict(id="FAQ-WAR", topic="warranty", version="FAQ", status="长期有效", doc=FAQ_DOC, clause="商品保修期多久", quote="默认一年，部分小家电为两年，以商品详情页标注为准。", start="2025-06-01", end="长期", keywords=["保修", "质保", "一年", "两年"]),
]

DIFFS = [
    ("无理由退货", "7 天", "15 天", "15 天", "退货窗口翻倍，跨期订单最容易答错"),
    ("换货期限", "15 天", "30 天", "30 天", "换货窗口翻倍"),
    ("物流赔付门槛", "超过 72 小时", "超过 48 小时", "超过 48 小时", "边界单从“不赔”变“应赔”"),
    ("物流赔付比例", "5%", "8%", "8%", "单笔赔付金额上升 3 个百分点"),
    ("首次响应 SLA", "12 小时", "4 小时", "4 小时", "服务态度类考核更紧"),
    ("解决时效", "质量问题 24 小时", "所有工单 24 小时；服务态度 4 小时", "同 v2", "v1 未覆盖非质量工单"),
    ("金卡非质量退货运费", "客户承担", "商家全额承担", "商家承担，单笔≤20 元", "同一请求三个答案"),
    ("拒答边界", "未约定", "个人信息/未公开财务一律拒答", "同 v2", "v2 起才有明确边界"),
    ("版本衔接", "至 2026-03-31", "至 2026-11-30（变更单固定）", "2026-12-01 起", "v2 与 v2.1 不得重叠"),
]


def main() -> None:
    df = pd.DataFrame(ENTRIES)
    df.to_csv(MID / "知识条目表.csv", index=False, encoding="utf-8-sig")
    kb = {"reference_date": "2026-12-09", "entries": ENTRIES}
    (MID / "知识库.json").write_text(json.dumps(kb, ensure_ascii=False, indent=2), encoding="utf-8")
    diff = pd.DataFrame(DIFFS, columns=["条款", "v1.0", "v2.0", "v2.1", "实质影响"])
    diff.to_csv(MID / "政策差异表.csv", index=False, encoding="utf-8-sig")
    stats = {
        "entries": len(df),
        "by_version": df["version"].value_counts().to_dict(),
        "by_status": df["status"].value_counts().to_dict(),
        "policy_entries": int((df["version"] != "FAQ").sum()),
        "faq_entries": int((df["version"] == "FAQ").sum()),
        "diff_count": len(diff),
    }
    (MID / "kb_summary.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
