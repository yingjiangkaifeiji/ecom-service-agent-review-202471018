# 202471018 潘彦孜
"""生成一页纸摘要与答辩演讲稿（docx/pdf/md）。"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "04_报告"
DEMO = ROOT / "05_演示"
DEMO.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x17, 0x32, 0x4D)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
GREY = RGBColor(0x60, 0x74, 0x82)
BODY_FONT = "Noto Serif CJK SC"
HEAD_FONT = "Noto Sans CJK SC"


def font(run, name=BODY_FONT, size=10.5, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = size
    run.bold = bold
    if color:
        run.font.color.rgb = color


def setup(doc, top=2.0, bottom=1.8, left=2.2, right=2.2):
    s = doc.sections[0]
    s.page_width = Cm(21)
    s.page_height = Cm(29.7)
    s.top_margin = Cm(top)
    s.bottom_margin = Cm(bottom)
    s.left_margin = Cm(left)
    s.right_margin = Cm(right)
    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(10.5)
    st._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    st.paragraph_format.line_spacing = 1.25
    st.paragraph_format.space_after = Pt(3)


def p(doc, text="", size=10.5, bold=False, color=None, align=None, first=0, before=0, after=3, line=1.25):
    para = doc.add_paragraph()
    pf = para.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if first:
        pf.first_line_indent = Cm(first)
    if align is not None:
        para.alignment = align
    r = para.add_run(text)
    font(r, BODY_FONT, Pt(size), bold, color)
    return para


def h(doc, text, size=13.5, color=NAVY, before=8, after=3):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(before)
    para.paragraph_format.space_after = Pt(after)
    para.paragraph_format.keep_with_next = True
    r = para.add_run(text)
    font(r, HEAD_FONT, Pt(size), True, color)
    return para


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "3")
        e.set(qn("w:color"), "C9D6DF")
        b.append(e)
    tcPr.append(b)


def table(doc, headers, rows, widths, size=8.6):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade(c, "17324D")
        borders(c)
        para = c.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(0)
        r = para.add_run(htxt)
        font(r, HEAD_FONT, Pt(size), True, RGBColor(0xFF, 0xFF, 0xFF))
    for ri, row in enumerate(rows):
        tr = t.add_row()
        for i, val in enumerate(row):
            c = tr.cells[i]
            c.width = Cm(widths[i])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            borders(c)
            if ri % 2:
                shade(c, "F7FAFB")
            para = c.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.1
            r = para.add_run(str(val))
            font(r, BODY_FONT, Pt(size), i == 0 and ri == 0)
    return t


def summary():
    doc = Document()
    setup(doc, top=1.6, bottom=1.4, left=2.0, right=2.0)
    # 标题
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(2)
    r = para.add_run("题目 H：电商客服智能体与差评归因助手")
    font(r, HEAD_FONT, Pt(16), True, NAVY)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(2)
    r = para.add_run("一页纸摘要")
    font(r, HEAD_FONT, Pt(10.5), False, TEAL)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(8)
    r = para.add_run("潘彦孜｜202471018｜24 级电商（商务智能方向）班｜指导教师：孙智广")
    font(r, BODY_FONT, Pt(8.8), False, GREY)

    h(doc, "一句话结论", 11.5, TEAL, 0, 2)
    p(doc, "先用口径把“差评在说什么”说清楚，再让助手在版本、原文和拒答边界内回答；助手能查条款，但不能替代人。", 10.2, False, None, None, 0, 4)

    h(doc, "数据与做法", 11.5, TEAL, 6, 2)
    p(doc, "使用课程发放包中的 2,734 条工单、3,590 条评价主表和 500 条 2026-12 增量，以及 v1/v2/v2.1 三版售后政策和商品 FAQ。工单去重后 2,731 条；评价保留空文本与反讽，不把“没写字”当成“没意见”。", 9.8, first=0.6)
    p(doc, "五段流程：原始材料 → 清洗与 30 条人工基准 → 六类归因与 30 条政策知识 → 离线助手与 28 题评测 → 报告与留痕。所有数字由 01—07 号脚本重跑，所有回答回条款。", 9.8, first=0.6)

    h(doc, "关键结果", 11.5, TEAL, 6, 2)
    rows = [
        ("差评归因", "1,466 条差评：服务响应 24.69%+履约时效 23.40%=48.09%；质量与破损 19.24%，描述偏差 13.57%，退换流程 11.05%，证据不足 8.05%。"),
        ("SLA 双口径", "原始 sla_breach 71.48% 按解决时长算；按首次响应重算 13.37%；服务态度类首响超时 66.57%。"),
        ("反讽与空文本", "反讽 624 条，1—2 星 505 条（34.45%），2—3 星另 250 条；空文本 287 条（7.99%），其中差评 118 条。"),
        ("政策版本", "30 条知识（现行 9、历史 15、长期 6），9 处实质差异；4 张裁定卡中 T01483/T01682 最能说明“同一时长、不同结论”。"),
        ("人工对账", "30 条人工基准与规则 28/30 一致，93.33%；2 条“尺码偏小、换货麻烦”保留差异并逐条解释。"),
        ("助手评测", "设计集 28/28；压力集首跑 6/10，补口语表达后 10/10；盲测 8/8。100% 是模板题上限，不是开放泛化。"),
    ]
    table(doc, ["维度", "结果"], rows, [3.0, 14.0], 8.3)

    h(doc, "三条业务建议", 11.5, TEAL, 7, 2)
    p(doc, "1. 把 sla_breach 拆成首响超时和解决超时，考核只看首响；否则每月都会被 71% 的解决超时吓一次。", 9.6, first=0.4)
    p(doc, "2. 反讽、空文本、刷单做成差评看板的必经清洗关卡，先标记再排序；只按星级会把“质量真棒，拆开就裂了”当好评。", 9.6, first=0.4)
    p(doc, "3. 助手先做内部口径查询工具，不做对外客服；描述偏差+退换流程合计 24.62%，先补尺码表、实物图和退换指引。", 9.6, first=0.4)

    h(doc, "局限与边界", 11.5, TEAL, 7, 2)
    p(doc, "评价文本只有 15 种模板，规则本质是模板匹配；刷单只识别 8 条强证据，47 行同客户同 SKU 五星只作线索；CSAT 缺失 30.39%，前后对比不具统计意义；直播渠道无工单数据，只更新枚举，不编造超时率；v2.1 只有评价增量，政策对工单的影响只能说到 2026-11。", 9.4, first=0.4)

    out = REPORT / "202471018-潘彦孜-题目H-一页纸摘要.docx"
    doc.save(out)
    print("summary", out)
    return out


SPEECH = """# 202471018 潘彦孜｜题目 H 答辩演讲稿

各位老师好，我是 24 级电商（商务智能方向）班的潘彦孜，学号 202471018。我汇报的题目是“电商客服智能体与差评归因助手”。

先说我为什么做这个题。云集市客服中心 2026 年 4 月把售后政策从 v1 切到 v2，退货从 7 天变 15 天，换货从 15 天变 30 天，物流赔付门槛从 72 小时变 48 小时。政策变了，培训没跟上，老坐席还在按旧口径回答。客户按新政策要求赔付被拒，投诉就上来了。所以我做的不是“会聊天的机器人”，而是三件事：差评到底在说什么，政策在哪一天适用哪一版，什么问题必须拒答。

数据是课程发放包里的 2,734 条工单、3,590 条评价主表、500 条 12 月增量，还有 v1、v2、v2.1 三版政策和一份 FAQ。工单去重后 2,731 条。我先做质量检查：3 条重复工单、287 条空文本、624 条反讽、主表 8 条刷单强证据。特别说一下，原始字段 sla_breach 的 71.48% 是按解决时长算的，不是首次响应；按政策定义的首次响应重算只有 13.37%。这个字段如果不拆，后面的建议会全错。

差评归因我没有按“好评/差评”二分类，而是分六类：质量与破损、履约时效、服务响应、描述偏差、退换流程、证据不足。1,466 条差评里，服务响应 24.69%，履约时效 23.40%，两类合计 48.09%；质量与破损 19.24%。也就是说，客户最常抱怨的是“没人理”和“等太久”，不是先抱怨东西坏。这个结论和直觉不一样，但数据支持它。12 月增量里质量类升到 36%，所以我又补了一句：结构会变，不能把 11 月前的排序直接外推。

人工基准我抽了 2026 年 5 月的 30 条差评，空文本 5 条、反讽 9 条、直述 16 条。人工和规则对账 28 比 30，一致率 93.33%。两条差异都是“尺码偏小，换货麻烦”：人工判描述偏差，规则判退换流程。我没有为了凑 100% 改标注，差异留在报告里，因为它说明“主诉优先级”本身有歧义。

政策部分，我把三版政策拆成 30 条知识，每条都有来源、条款号、原文、生效起止和版本状态。v2.1 上线后，v2 就改成历史作废，截止 2026 年 11 月 30 日，避免两个版本同时“现行”。三版比对出 9 处差异，其中 6 处会直接改变答案。最典型的是金卡非质量退货运费：v1 客户承担，v2 商家全额，v2.1 单笔不超过 20 元。同一句话，三个日期三个答案。我用 4 张真实工单做裁定卡：T01483 是 3 月 24 日，解决 69.3 小时，v1 的 72 小时下不赔，按 v2 的 48 小时就会赔 8%；T01682 是 5 月 2 日，65.6 小时，v2 下应赔，按 v1 会拒赔。

助手是一个离线单文件 HTML，不联网。回答固定三段：结论、依据、版本提示；依据必须带文档名、条款号、原文和生效区间。遇到个人信息、未公开财务、材料没写的问题，先拒答再说明原因。评测分三组：设计集 28 题，28 题全过；压力集 10 题，首跑只有 6 题过，失败在“快递晚了两天”“客服四个小时没回复”这类口语，补词表和意图后 10 题全过；盲测 8 题全过。这里我要主动说明：设计集和知识库同源，28/28 是上限值，不等于开放问法都能答。压力集首跑 6/10 我保留在交付包里，没有删。

最后是结论和局限。五条洞察里，最重要的两条：第一，差评主因是服务响应和履约时效，不是质量；第二，71.48% 不是首响超时，首响只有 13.37%。建议按“先口径、再流程、后系统”改：拆 SLA 字段，把反讽、空文本、刷单做成必经清洗，助手先做内部查询工具、不做对外客服。局限也写清楚：评价文本只有 15 种模板，规则本质是模板匹配；CSAT 缺失 30.39%，前后对比不具统计意义；直播渠道没有工单数据，我不编造超时率；v2.1 只有评价增量，政策对工单的影响只能说到 2026 年 11 月。

我的汇报到这里，谢谢各位老师。
"""


def speech():
    md = DEMO / "202471018-潘彦孜-题目H-演讲稿.md"
    md.write_text(SPEECH, encoding="utf-8")

    doc = Document()
    setup(doc, top=2.2, bottom=2.0, left=2.6, right=2.4)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(4)
    r = para.add_run("题目 H：电商客服智能体与差评归因助手")
    font(r, HEAD_FONT, Pt(16), True, NAVY)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(2)
    r = para.add_run("答辩演讲稿")
    font(r, HEAD_FONT, Pt(10.5), False, TEAL)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(10)
    r = para.add_run("潘彦孜｜202471018｜24 级电商（商务智能方向）班｜指导教师：孙智广")
    font(r, BODY_FONT, Pt(8.8), False, GREY)

    # 按空行分段，去掉 markdown 标题
    blocks = [b.strip() for b in SPEECH.split("\n\n") if b.strip()]
    for b in blocks:
        if b.startswith("# "):
            continue
        if b.startswith("各位老师好"):
            p(doc, b, 10.8, first=0.74)
        else:
            p(doc, b, 10.8, first=0.74)
    out = DEMO / "202471018-潘彦孜-题目H-演讲稿.docx"
    doc.save(out)
    print("speech", out, "chars", len(SPEECH))
    return out


if __name__ == "__main__":
    summary()
    speech()
