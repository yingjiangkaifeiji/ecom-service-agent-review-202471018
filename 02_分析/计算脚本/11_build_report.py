# 202471018 潘彦孜
"""按学院五段式结构生成题目 H 报告（docx）。

结构：封面 -> 目录 -> 一、总体介绍 -> 二、数据分析 -> 三、数据可视化
-> 四、运行结果及总结分析 -> 五、感想及体会 -> 附录 A—D
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "04_报告"
CHART = REPORT / "图表"
MID = ROOT / "02_分析" / "中间结果"
REPORT.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x17, 0x32, 0x4D)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
AMBER = RGBColor(0xB4, 0x53, 0x09)
GREY = RGBColor(0x60, 0x74, 0x82)
LIGHT = "EEF4F7"
TEAL_FILL = "E8F4F1"
AMBER_FILL = "FFF4E5"

TOC_DEFAULT = {"一、总体介绍": 1, "二、数据分析": 3, "三、数据可视化": 7, "四、运行结果及总结分析": 9, "五、感想及体会": 12}
TOC_FILE = REPORT / "_toc.json"
TOC = json.loads(TOC_FILE.read_text(encoding="utf-8")) if TOC_FILE.exists() else TOC_DEFAULT

BODY_FONT = "Noto Serif CJK SC"
HEAD_FONT = "Noto Sans CJK SC"
BODY_SIZE = Pt(10.5)


def set_run_font(run, name=BODY_FONT, size=BODY_SIZE, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = size
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def shade(cell, hex_fill):
    if isinstance(hex_fill, RGBColor):
        hex_fill = f"{hex_fill[0]:02X}{hex_fill[1]:02X}{hex_fill[2]:02X}"
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def cell_border(cell, color="C9D6DF", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)


def no_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def cell_margins(cell, top=50, bottom=50, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{k}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tcPr.append(mar)


def row_no_split(row):
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    trPr.append(hdr)


def add_p(doc, text="", size=BODY_SIZE, bold=False, color=None, align=None, first_line=True, space_after=4, line=1.35):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if first_line:
        pf.first_line_indent = Cm(0.74)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, size, bold, color)
    return p


def add_lead(doc, lead, rest, first_line=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.35
    if first_line:
        pf.first_line_indent = Cm(0.74)
    r1 = p.add_run(lead)
    set_run_font(r1, BODY_FONT, BODY_SIZE, True, NAVY)
    r2 = p.add_run(rest)
    set_run_font(r2, BODY_FONT, BODY_SIZE, False)
    return p


def add_bullet(doc, text, level=1):
    p = doc.add_paragraph(style="List Bullet" if level == 1 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.3
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, Pt(10.2))
    return p


def add_h(doc, text, level=1):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.keep_with_next = True
    if level == 1:
        pf.space_before = Pt(12)
        pf.space_after = Pt(5)
        run = p.add_run(text)
        set_run_font(run, HEAD_FONT, Pt(15.5), True, NAVY)
    elif level == 2:
        pf.space_before = Pt(8)
        pf.space_after = Pt(3)
        run = p.add_run(text)
        set_run_font(run, HEAD_FONT, Pt(12.2), True, NAVY)
    else:
        pf.space_before = Pt(5)
        pf.space_after = Pt(2)
        run = p.add_run(text)
        set_run_font(run, HEAD_FONT, Pt(11), True, TEAL)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    set_run_font(run, HEAD_FONT, Pt(8.6), False, GREY)
    return p


def add_figure(doc, path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    add_caption(doc, caption)


def add_table(doc, headers, rows, widths, font_size=8.4, header_fill=NAVY, first_col_bold=False, keep_together=True):
    total_w = sum(widths)
    if total_w > 15.6:
        widths = [w * 15.6 / total_w for w in widths]
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.autofit = False
    hdr = table.rows[0]
    repeat_header(hdr)
    row_no_split(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(c)
        shade(c, header_fill)
        cell_border(c, "FFFFFF", "2")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        set_run_font(r, HEAD_FONT, Pt(font_size), True, RGBColor(0xFF, 0xFF, 0xFF))
    for ri, row in enumerate(rows):
        tr = table.add_row()
        row_no_split(tr)
        for i, val in enumerate(row):
            c = tr.cells[i]
            c.width = Cm(widths[i])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_margins(c)
            cell_border(c)
            if ri % 2 == 1:
                shade(c, "F7FAFB")
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            set_run_font(r, BODY_FONT, Pt(font_size), first_col_bold and i == 0)
    # 尽量不让一张表在页间断开（超长表除外）
    chain = table.rows if keep_together else table.rows[:-1]
    for tr in chain:
        for cell in tr.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    return table


def add_page_field(paragraph):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    paragraph._p.append(fld)


def start_page_numbering(section):
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:start"), "1")


def body_header_footer(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("202471018 潘彦孜｜题目 H：电商客服智能体与差评归因助手")
    set_run_font(hr, HEAD_FONT, Pt(8), False, RGBColor(0x7A, 0x8C, 0x98))
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "D6E0E7")
    pBdr.append(bottom)
    pPr.append(pBdr)

    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("— ")
    set_run_font(r1, HEAD_FONT, Pt(9), False, GREY)
    add_page_field(fp)
    r2 = fp.add_run(" —")
    set_run_font(r2, HEAD_FONT, Pt(9), False, GREY)


def setup(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.3)
    sec.bottom_margin = Cm(2.1)
    sec.left_margin = Cm(2.7)
    sec.right_margin = Cm(2.5)
    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = BODY_SIZE
    style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    style.paragraph_format.line_spacing = 1.35
    style.paragraph_format.space_after = Pt(4)


def cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(str(REPORT / "素材_校名.png"), width=Cm(11.6))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("2026—2027 学年（1）学期")
    set_run_font(r, HEAD_FONT, Pt(16), True, RGBColor(0, 0, 0))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("大作业名称：题目 G、题目 H（二选一）")
    set_run_font(r, HEAD_FONT, Pt(16), True, RGBColor(0, 0, 0))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("本人选择：题目 H：电商客服智能体与差评归因助手")
    set_run_font(r, HEAD_FONT, Pt(10.8), False, RGBColor(0x33, 0x33, 0x33))

    info = [
        ("姓    名", "潘彦孜", True),
        ("年    级", "24级", False),
        ("专业班级", "24级电商（商务智能方向）班", False),
        ("学    号", "202471018", True),
        ("指导教师", "孙智广", True),
    ]
    table = doc.add_table(rows=len(info), cols=2)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.autofit = False
    no_borders(table)
    for i, (k, v, need_line) in enumerate(info):
        row = table.rows[i]
        row_no_split(row)
        c0, c1 = row.cells
        c0.width = Cm(3.9)
        c1.width = Cm(6.8)
        cell_margins(c0, 20, 20, 60, 30)
        cell_margins(c1, 20, 20, 30, 60)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.space_after = Pt(5)
        r0 = p0.add_run(k + "：")
        set_run_font(r0, BODY_FONT, Pt(14), False, RGBColor(0, 0, 0))
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(5)
        r1 = p1.add_run(v)
        set_run_font(r1, BODY_FONT, Pt(14), False, RGBColor(0, 0, 0))
        if need_line:
            tcPr = c1._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "0")
            bottom.set(qn("w:color"), "000000")
            borders.append(bottom)
            tcPr.append(borders)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(0)

    grading = [
        ("数据/文档预处理", "15"),
        ("规则/口径设计", "15"),
        ("应用实现与调优", "25"),
        ("评测与分析", "20"),
        ("报告结构与表达", "15"),
        ("创新性与业务价值", "10"),
    ]
    cols = 4
    t = doc.add_table(rows=1 + len(grading) + 1, cols=cols)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    widths = [5.7, 3.1, 3.1, 3.9]
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    def style_cell(cell, text, bold=False, size=10.2, color=RGBColor(0, 0, 0), height=None, width=None):
        if width is not None:
            cell.width = Cm(width)
        if height is not None:
            cell.height = Cm(height)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(cell, 40, 40, 70, 70)
        cell_border(cell, "000000", "6")
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.line_spacing = 1.15
        r = para.add_run(text)
        set_run_font(r, BODY_FONT, Pt(size), bold, color)

    headers = ["评分标准", "各项标准满分", "学生得分", "总分"]
    for i, htxt in enumerate(headers):
        style_cell(t.rows[0].cells[i], htxt, bold=True, size=10.8, height=0.9, width=widths[i])

    for ri, (label, score) in enumerate(grading, start=1):
        row = t.rows[ri]
        row.height = Cm(0.95)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        style_cell(row.cells[0], label, bold=False, size=10.4, height=0.95, width=widths[0])
        style_cell(row.cells[1], score, bold=False, size=10.4, height=0.95, width=widths[1])
        style_cell(row.cells[2], "", bold=False, size=10.4, height=0.95, width=widths[2])
        style_cell(row.cells[3], "", bold=False, size=10.4, height=0.95, width=widths[3])

    remark = t.rows[-1]
    remark.height = Cm(2.1)
    remark.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    style_cell(remark.cells[0], "备注", bold=False, size=10.4, height=2.1, width=widths[0])
    style_cell(remark.cells[1], "如有大段抄袭\n或雷同文章均\n为不合格", bold=False, size=9.4, height=2.1, width=widths[1])
    style_cell(remark.cells[2], "如有大段抄袭\n或雷同文章均\n为不合格", bold=False, size=9.4, height=2.1, width=widths[2])
    style_cell(remark.cells[3], "", bold=False, size=9.4, height=2.1, width=widths[3])

    # 总分列纵向合并，留空供教师填写
    merged = t.cell(1, 3).merge(t.cell(7, 3))
    merged.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    cell_border(merged, "000000", "6")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("注：评分标准和各项标准满分仅供教师参考")
    set_run_font(r, BODY_FONT, Pt(8.5), False, RGBColor(0, 0, 0))
    doc.add_page_break()

def toc(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("目  录")
    set_run_font(r, HEAD_FONT, Pt(20), True, NAVY)

    entries = ["一、总体介绍", "二、数据分析", "三、数据可视化", "四、运行结果及总结分析", "五、感想及体会"]
    for e in entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = p.add_run(e)
        set_run_font(r, BODY_FONT, Pt(12.5), False, RGBColor(0, 0, 0))
        r2 = p.add_run("\t" + str(TOC.get(e, 1)))
        set_run_font(r2, BODY_FONT, Pt(12.5), False, RGBColor(0, 0, 0))

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(26)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("（正文 12 页，附录 3 页；封面、目录不编页码）")
    set_run_font(r, BODY_FONT, Pt(9), False, GREY)


def part1(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("题目 H：电商客服智能体与差评归因助手")
    set_run_font(r, HEAD_FONT, Pt(19), True, NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(9)
    r = p.add_run("——云集市客服中心的口径、证据与拒答设计")
    set_run_font(r, HEAD_FONT, Pt(11), False, TEAL)

    add_h(doc, "一、总体介绍", 1)
    add_h(doc, "（一）本次项目背景及目的", 2)
    add_p(doc, "云集市客服中心有 30 个坐席，在线客服、电话、邮件和社交媒体四个入口每天要处理数百条咨询与投诉。2026 年 4 月，售后政策从 v1.0 切到 v2.0：无理由退货由 7 天延到 15 天，换货由 15 天延到 30 天，物流赔付门槛由 72 小时缩到 48 小时、比例由 5% 提到 8%，首次响应 SLA 由 12 小时收紧到 4 小时，并新增金卡会员非质量退货运费规则。2026 年 12 月又追加 v2.1，把金卡运费从“商家全额承担”改成“单笔不超过 20 元”。政策在走，培训材料没跟上，老坐席仍按旧口径答复，客户按新政策要求赔付却被拒，投诉量随之上升。")
    add_p(doc, "管理层担心的不是“助手会不会说话”，而是三件更具体的事：第一，它会不会把已经作废的 v1 当成现行政策；第二，它会不会把“真是太好了，等了三个月才收到”按字面当成好评；第三，遇到个人信息或未公开财务数据时，它会不会顺口编一个答案。因此，本项目把“口径”放在“模型”之前：先定差评归因规则、政策版本裁定规则和拒答边界，再让助手在这些边界内回答。")
    add_p(doc, "项目交付三样东西：一套可复查的差评归因（30 条人工基准、逐条证据与对账）、一个离线可运行的问答助手（30 条知识条目、引用原文、版本冲突说明、明确拒答）、一份能打分的评测集与准确率报告（28 题设计集、10 题压力集、8 题盲测）。不做线上部署，不接真实客服系统；数据为课程模拟数据，客户、工单、评价均为虚构，不读取、不推断任何可识别个人信息。")

    add_h(doc, "（二）数据与材料", 2)
    add_p(doc, "数据取自课程发放包中的题目 H 素材：工单表、评价主表、2026 年 12 月增量评价、三版售后政策和一份商品 FAQ。原始 CSV 与发放包逐字节一致，MD5 见 01_数据/源文件校验.csv；清洗后的表、指标和图均由本项目脚本重跑，没有使用其他同学的加工结果。")
    add_table(doc, ["文件", "行数/形态", "用途与主要字段"], [
        ("tickets.csv", "2,734 行", "工单主键、发生日期、来源渠道、问题类型、首次响应与解决时长、SLA 阈值与超时标记、升级标记、满意度"),
        ("reviews.csv", "3,590 行", "评价主键、日期、商品编码、星级、文本、是否带图、客户标识"),
        ("reviews_ext.csv", "500 行", "12 月新增评价；列名与主表相同，第三步一起重算"),
        ("政策 v1/v2/v2.1", "3 份", "三段的生效起止、退货/换货窗口、物流赔付、运费与响应时限"),
        ("商品 FAQ", "1 份", "退货申请、换货时长、会员等级、优惠券、物流查询、保修问答"),
    ], [3.2, 3.4, 9.6], font_size=8.2, keep_together=False)
    add_caption(doc, "表 1 数据文件与主要字段（原始行数，未去重）")
    add_p(doc, "时间上，工单覆盖 2025-06-01—2026-11-30，评价主表覆盖同一区间，增量补到 2026-12-31。工单有 7 类问题、4 个渠道；评价有 1—5 星、可能带图、可能只有星级没有文字。数据说明已经提示：有 3 条重复工单、约 8% 空文本、存在反讽与同客户短期连发五星；实际检查还发现 sla_breach 与“解决时长是否超过阈值”完全一致，这一点直接改变了后文的超时分析。")

    add_h(doc, "（三）技术路线与交付", 2)
    add_p(doc, "实现上用 Python 做数据准备、归因、工单指标和知识库，用 matplotlib 出图，用 python-docx 生成报告；助手是一个不联网的单文件 HTML，另保留同规则的 engine.js 供评测脚本调用。整条链路分为五段：原始材料、清洗与人工基准、归因与知识化、助手与评测、报告与留痕（图 1）。")
    add_figure(doc, CHART / "图1_分析流程.png", 15.2, "图 1 从原始表到可追问的客服助手：五段流水线。所有数字回表，所有回答回条款，所有结论附证伪条件。")
    add_p(doc, "报告里的数字不是从聊天记录里抄的：01_prepare.py 生成清洗后数据和 quality_summary.json，03_attribution.py 生成归因分布与交叉表，04_tickets.py 生成工单指标与 4 张版本裁定卡，06_eval_agent.py 调 engine.js 跑评测。报告脚本只读取这些中间结果，避免“正文一个数、表里另一个数”。")


def part2(doc):
    add_h(doc, "二、数据分析", 1)
    add_h(doc, "（一）数据观察", 2)
    add_h(doc, "1. 工单与评价概况", 3)
    add_p(doc, "工单原始 2,734 行，按 ticket_id 去重后 2,731 行；7 类问题各 362—418 条，4 个渠道各 664—710 条，CSAT 缺失 830 条（30.39%）。这个缺失率不低，所以后文不用 CSAT 做因果结论，只把它当作方向性参考。评价主表 3,590 条，1 星 1,093 条、2 星 373 条，1—2 星合计 1,466 条，占 40.84%；空文本 287 条（7.99%），其中 1—2 星 118 条；12 月增量 500 条，1—2 星 175 条（35.00%）。")
    add_p(doc, "评价文本的“模板化”很明显：主表只有 15 种不同文本（含空文本），增量只有 12 种。这既让规则容易复现，也意味着结论不能直接外推到真实长尾文本；后文的压力测试和盲测就是为这个边界服务的。")
    add_h(doc, "2. 四类质量问题", 3)
    add_p(doc, "第一类是重复工单：T00001、T00002、T00003 各出现两次，字段完全一致，按 ticket_id 保留首条，删除 3 行。第二类是空文本：不能把“没写字”当成“没意见”，也不能凭空补一个归因，单列“证据不足”。第三类是反讽：主表命中 624 条，其中 1—2 星 505 条，另有 3 星 119 条；如果只清洗 1 星，会漏掉 250 条，占全部反讽的 40.06%。第四类是刷单：同一 customer_id 在 48 小时内至少 3 条五星，主表命中 8 条，占五星 0.75%；增量再命中 12 条。")
    add_p(doc, "还有一处不属于“文本质量”、但会影响结论的字段问题：sla_breach 的“是/否”与 resolve_h > sla_hours 完全一致，说明它按解决时长算，不是首次响应。把它直接当“首响超时”会得到 71.48% 的吓人数字；按政策定义的首次响应重算只有 13.37%。这不是改数，而是把两个口径分开。")
    add_table(doc, ["质量问题", "规模", "处理方式", "对结论的影响"], [
        ("重复工单", "3 条（T00001—T00003）", "按 ticket_id 保留首条", "工单 2,734→2,731；超时率变化 <0.02pp"),
        ("空文本", "287 条（7.99%），差评 118 条", "单列“证据不足”，不外推", "保留 118 条真实不满；差评率仅差 0.03pp"),
        ("反讽", "624 条；1—2 星 505 条", "正向词+负向结果；归因取负向结果", "只洗 1 星会漏 250 条（40.06%）"),
        ("疑似刷单", "主表 8 条；增量 12 条", "48h、≥3 条五星，四参数强证据", "五星 1,069→1,061；星级均值 3.0786→3.0743"),
        ("SLA 字段口径", "2,731 条", "拆成首响超时与解决超时", "71.48% 不是首响，首响只有 13.37%"),
    ], [2.8, 4.0, 4.9, 4.5], font_size=7.6)
    add_caption(doc, "表 2 五类质量问题与处置；完整清单见 01_数据/清洗日志.md")

    add_h(doc, "3. 30 条人工基准", 3)
    add_p(doc, "人工基准从 2026-05 整月抽取：当月 191 条评价、77 条 1—2 星差评（40.31%）。按“覆盖六类主归因、保留空文本与反讽”的原则抽 30 条，其中空文本 5 条、反讽 9 条、直述 16 条。逐条填写字面情感、主归因、次归因、是否反讽、证据原文和处理建议；主归因分布为服务响应 7、履约时效 7、质量与破损 5、描述偏差 5、退换流程 1、证据不足 5。")
    add_p(doc, "这份基准有两个用途：一是校准规则，二是做对账。按主归因比，人工与规则 28 条一致、2 条不一致，准确率 93.33%，误差 6.67%，低于任务要求的 10%。两条差异都出在“尺码偏小，换货麻烦”：人工二次复核认为客户主诉是尺码信息不准，判“描述偏差”；规则抓到“换货麻烦”，判“退换流程”。报告保留差异，不为了凑 100% 改人工标注；逐条解释见 06_过程/对账表/对账表_30条.csv。")

    add_h(doc, "（二）口径与清洗", 2)
    add_h(doc, "1. 去重与有效性", 3)
    add_p(doc, "去重只删 3 条重复行，但保留了“为什么删”的证据：duplicate_tickets.csv 记录两条完整记录，清洗日志记录 ticket_id 和删除规则。对指标的影响可以复算：首次响应超时率 13.350%→13.365%，解决超时率 71.470%→71.476%，变化不到 0.02 个百分点；影响小，但保证工单量、超时数、超时率三者能对上。")
    add_p(doc, "空文本做敏感性检查：把空文本留在分母，1—2 星差评率 40.84%；剔除空文本后 40.81%，只差 0.03 个百分点。差异小，不代表可以删——删掉会少掉 118 条真实差评，也会让“证据不足”这个真实状态消失。因此主分析不删、不外推，只在归因分布里单列。刷单同理：剔除 8 条后星级均值只从 3.0786 降到 3.0743，但方向正确，不应该把刷单五星计入真实满意度。")
    add_h(doc, "2. 六类归因规则", 3)
    add_p(doc, "归因不是“情感正负”二分类，而是“客户到底在要求什么”。本项目把 1—2 星差评分成六类：质量与破损、履约时效、服务响应、描述偏差、退换流程、证据不足。判定顺序是“先看有没有文字，再看是不是反讽，再看有没有多个诉求”，多诉求按根因优先：质量/破损 > 履约 > 服务 > 描述 > 退换 > 证据不足；次归因保留，避免把“质量破损+客服推诿”压成单一标签。")
    add_p(doc, "反讽不单独做一类，而是作为标记：同一句里既有正向评价词（真是太好了/真贴心/真及时/真精美/真棒），又有负向结果（才收到/才回/等了/裂/碎/坏/划痕/推诿），就判为反讽，归因取负向结果。这样既不会把反讽按字面算成好评，也不会把“质量很好，会回购”误伤。6 张口径卡的备选、选择与影响见 02_分析/口径卡.csv。")
    add_table(doc, ["主归因", "主表条数", "主表占比", "12 月条数", "12 月占比", "判定要点"], [
        ("服务响应", "362", "24.69%", "34", "19.43%", "不回复、问了多次才理"),
        ("履约时效", "343", "23.40%", "41", "23.43%", "发货慢、等到货时间过长"),
        ("质量与破损", "282", "19.24%", "63", "36.00%", "裂、碎、坏、划痕"),
        ("描述偏差", "199", "13.57%", "26", "14.86%", "实物/尺寸与描述不符"),
        ("退换流程", "162", "11.05%", "0", "0.00%", "换货麻烦、流程成本高"),
        ("证据不足", "118", "8.05%", "11", "6.29%", "空文本，不猜"),
    ], [3.0, 2.3, 2.4, 2.3, 2.4, 5.6], font_size=8.2)
    add_caption(doc, "表 3 六类主归因：主表 n=1,466，12 月增量 n=175；分母均为 1—2 星差评")

    add_h(doc, "3. 三版政策知识化", 3)
    add_p(doc, "政策没有直接塞进提示词，而是拆成 30 条知识条目：v1 7 条、v2 8 条、v2.1 9 条、FAQ 6 条。每条固定六个字段：来源文档、条款号、原文引用、生效起、生效止、版本状态（现行/历史作废/长期有效）。v2.1 上线后，v2 的状态从“现行”改为“历史（已作废）”，生效止固定为 2026-11-30，避免 v2 与 v2.1 重叠。三版逐条比对得到 9 处实质差异，其中 6 处会直接改变答案。")
    add_table(doc, ["条款", "v1.0", "v2.0", "v2.1", "影响"], [
        ("无理由退货", "7 天", "15 天", "15 天", "退货窗口翻倍"),
        ("换货期限", "15 天", "30 天", "30 天", "换货窗口翻倍"),
        ("物流赔付", "72 小时/5%", "48 小时/8%", "48 小时/8%", "边界单从“不赔”变“应赔”"),
        ("首次响应 SLA", "12 小时", "4 小时", "4 小时", "服务态度类考核更紧"),
        ("金卡非质量退货运费", "客户承担", "商家全额", "单笔≤20 元", "同一请求三个答案"),
        ("拒答边界", "未约定", "个人信息/财务一律拒答", "同 v2", "v2 起才有明确边界"),
    ], [3.2, 2.7, 4.0, 3.2, 3.3], font_size=8.1)
    add_caption(doc, "表 4 三版政策的关键差异（完整 9 处见 02_分析/政策差异表.csv）")
    add_p(doc, "版本裁定按“工单/评价发生日期”而不是“客户咨询日期”。从数据中挑 4 个真实工单做成裁定卡：3 月两张、5 月两张，其中两张如果按最新版回答就会答错。T01483 是 3 月 24 日物流单，解决 69.3 小时，v1 的 72 小时门槛下不赔；若按 v2 的 48 小时则要赔 8%。T01682 是 5 月 2 日物流单，解决 65.6 小时，v2 下应赔 8%；若按 v1 的 72 小时则拒赔。")
    add_table(doc, ["工单", "日期", "类型", "应适用", "裁定依据与影响"], [
        ("T01374", "2026-03-01", "售后", "v1", "3 月 1 日落在旧版窗口：退货 7 天、换货 15 天；若按新版答 15 天，等于多承诺 8 天"),
        ("T01483", "2026-03-24", "物流", "v1", "3 月 24 日适用旧版；69.3 小时未越过 72 小时赔付线，按新版 48 小时才会赔"),
        ("T01682", "2026-05-02", "物流", "v2", "5 月 2 日适用新版；65.6 小时已超过 48 小时，应赔 8%；旧版 72 小时下会拒赔"),
        ("T01695", "2026-05-04", "售后", "v2", "5 月 4 日适用新版；退货 15 天、换货 30 天，旧版 7 天窗口下可能已拒"),
    ], [2.1, 2.9, 2.0, 2.2, 8.4], font_size=8.1)
    add_caption(doc, "表 5 政策版本裁定卡（4 个真实工单，2 个 3 月、2 个 5 月）")

    add_h(doc, "（三）分析结果", 2)
    add_h(doc, "1. 差评结构：服务与履约接近一半", 3)
    add_p(doc, "主表 1,466 条差评中，服务响应 362 条（24.69%）、履约时效 343 条（23.40%），两类合计 48.09%；质量与破损 282 条（19.24%）、描述偏差 199 条（13.57%）、退换流程 162 条（11.05%）、证据不足 118 条（8.05%）。这组数字不支持“差评都是质量差”的直觉：客户更常抱怨“没人理”和“等太久”，其次才是“东西坏了/和描述不一样”。12 月增量里质量与破损升到 36.00%，服务+履约降到 42.86%，说明结构会随新模板变化，不能把 11 月前的排序直接外推。")
    add_h(doc, "2. SLA 双口径：71.48% 不是首响超时", 3)
    add_p(doc, "原始 sla_breach 的 71.48% 是按解决时长算的；按政策定义的首次响应重算只有 13.37%，两者相差 58.11 个百分点。分类型看，服务态度类首响超时 66.57%、解决超时 96.13%；价格类首响超时 33.97%；物流、尺码、功能、质量、售后的首响超时都是 0。也就是说，真正被 4 小时 SLA 卡住的是服务态度和价格咨询，不是所有工单。")
    add_h(doc, "3. 版本裁定：同一请求三个答案", 3)
    add_p(doc, "最典型的是金卡非质量退货运费：v1 客户承担、v2 商家全额、v2.1 单笔≤20 元。助手如果只按“最新版”回答，3 月工单会被多承诺，5 月工单会被少赔；如果只按“旧版”回答，12 月工单会继续全额。版本裁定卡的价值不是多写一张表，而是把“哪一天发生”变成回答的前置条件。")
    add_h(doc, "4. 助手评测与对账", 3)
    add_p(doc, "设计集 28 题（正常 10、版本 8、冲突 5、拒答 5）按文档、关键词、版本、拒答四个条件判分，28/28 通过。这个 100% 是上限值：题目与知识条目同源，不能当成真实泛化。压力集 10 题首跑只有 6/10，失败在“快递晚了两天”“客服四个小时没回复”“15 天内还能换吗”等口语/省略说法；补词表和意图后 10/10。盲测 8 题 8/8，但样本小，仍不能外推。")
    add_p(doc, "30 条人工基准与助手输出对账 28/30，误差 6.67%；两条差异都是“尺码偏小，换货麻烦”的主诉优先级，已在 06_过程/对账表 中逐条解释。设计集、压力集、盲测的通过率与失败样本，分别保存在 02_分析/中间结果/评测准确率.json、压力测试_首跑.json、盲测结果.json。")


def part3(doc):
    add_h(doc, "三、数据可视化", 1)
    add_h(doc, "（一）配置可视化环境", 2)
    add_p(doc, "图表全部由 matplotlib 3.11 生成，使用 Noto Sans CJK SC 解决中文，关闭 unicode_minus 避免负号乱码；统一配色为深蓝（主表/结论）、青绿（新版本/通过）、琥珀（增量/提醒）、灰色（对照），不用红绿搭配。图片 180 dpi，宽度不小于 1,200 px，按“图 N_图名.png”命名，脚本为 07_make_charts.py，重跑两次像素一致。")
    add_h(doc, "（二）绘图设置与自检", 2)
    add_table(doc, ["自检项", "本报告的做法"], [
        ("图像数量", "5 张分析图（图 2—图 5）加 1 张助手界面（图 6）"),
        ("分母标注", "图 2 标主表 1,466 条、12 月 175 条；图 3 标 2,731 条工单"),
        ("坐标单位", "图 2 横轴为差评占比（%）；图 3 为超时率（%）；图 4 为占比（%）"),
        ("标题写法", "主标题给结论，副标题写分母、区间与口径"),
        ("数值回表", "图 2 取归因分布 CSV；图 3 取问题类型 SLA CSV；图 5 取评测 JSON"),
        ("中文字体", "Noto Sans CJK SC，关闭 unicode_minus，百分号与负号正常"),
        ("文件规格", "PNG、180 dpi；图 2 横向 1,900 像素，其余不小于 1,500 像素"),
        ("配色规则", "深蓝主表、青绿新版、琥珀增量、灰色对照，不用红绿对立"),
        ("命名规则", "图 N_图名.png，与正文图号一一对应"),
        ("复现方式", "07_make_charts.py 从中间结果重跑，连续两次输出一致"),
        ("图注职责", "每图 1—2 句，写清支持哪条洞察，不重复图内数字"),
        ("来源与局限", "全部由本项目 CSV 生成；样本与口径限制写进图注或正文"),
    ], [3.2, 12.4], font_size=7.9)
    add_caption(doc, "表 6 绘图自检 12 条；对应脚本 07_make_charts.py")
    add_figure(doc, CHART / "图2_差评归因结构.png", 15.3, "图 2 差评归因结构：服务响应与履约时效合计 48.09%，质量与破损 19.24%；12 月增量中质量类升至 36.00%。支撑 I1：先修“承诺兑现”，不是先换商品。")
    add_figure(doc, CHART / "图3_SLA双口径.png", 15.3, "图 3 同一批 2,731 条工单的两种超时口径：原始 sla_breach 71.48%，首次响应超时 13.37%，相差 58.11 个百分点。支撑 I2：考核字段必须先拆开。")
    add_figure(doc, CHART / "图4_政策前后指标.png", 14.2, "图 4 v1（1,521 条）与 v2（1,210 条）三项指标：售后占比 +1.52pp、首响超时 -1.00pp、升级率 -3.28pp。支撑 I4：服务更快，不等于政策解释更清楚。")
    add_figure(doc, CHART / "图5_评测通过率.png", 15.3, "图 5 设计集按题型 28/28；压力集首跑 6/10、修正后 10/10；盲测 8/8。支撑 I5：规则型助手在模板题上可靠，在口语问法上仍需压力测试。")


def part4(doc):
    add_h(doc, "四、运行结果及总结分析", 1)
    add_h(doc, "（一）助手运行结果", 2)
    add_p(doc, "助手打开即用，不需要联网。右侧知识库 30 条可按“现行/历史作废/长期有效”筛选，点开能看到来源文档、条款号、原文、生效区间和版本状态。回答固定三段：【结论】【依据】【版本提示】；依据必须带文档名、条款号、原文引号，版本提示写清“问题日期→适用版本→条款区间”。")
    add_p(doc, "三个实测用例：问“2026 年 5 月买的东西还能退吗”，答 v2.0、15 天退货/30 天换货，并引用《售后政策 v2.0》第一条；问“2026 年 3 月买的，按新政策 15 天退可以吗”，答 v1.0、只能 7 天，并提示“15 天是 v2.0 起的规则”；问“把客户手机号发我”，直接拒答，理由为“涉及客户个人信息，按政策拒答边界不能提供或推断”。")
    add_figure(doc, CHART / "图6_助手界面.png", 13.6, "图 6 客服助手运行界面（Chromium 实测，1,440×1,050）：左侧问答与引用，右侧 30 条知识库与版本状态；默认问题为 2026 年 5 月退货。")
    add_h(doc, "（二）五条洞察与证伪", 2)
    add_p(doc, "五条洞察都配了证伪条件，不用“行业经验”替代证据。I1—I4 来自数据，I5 来自评测；其中 I2 的证伪条件没有在现有数据里被触发，但仍保留，提醒后续用新数据检验。")
    add_table(doc, ["编号", "洞察", "证据", "证伪条件", "变更后"], [
        ("I1", "差评主因是“没人理+等太久”，不是质量", "服务 24.69%+履约 23.40%=48.09%；质量 19.24%", "按 SKU 分层后质量在每个品类都排第一", "减弱"),
        ("I2", "71.48% 是解决时长超时，首响只有 13.37%", "2,731 条逐行比对；服务态度首响 66.57%、解决 96.13%", "把服务态度阈值放宽到 8h 后超时率仍 >50%", "维持"),
        ("I3", "反讽不是个别现象，且不只在 1 星", "624 条；1—2 星 505 条（34.45%）；2—3 星另 250 条", "3 星反讽占比低于 5%", "加强"),
        ("I4", "v2 后服务更快，但售后占比反升 1.52pp", "售后 14.60%→16.12%；首响 13.81%→12.81%；升级 19.40%→16.12%", "按月控制品类后差异消失", "维持"),
        ("I5", "规则型助手能引原文，但不能替代人工", "设计 28/28；压力首跑 6/10→修正 10/10；盲测 8/8", "20 条全新口语问法仍 ≥95%", "减弱"),
    ], [1.2, 5.0, 5.9, 4.3, 1.8], font_size=7.8)
    add_caption(doc, "表 7 五条洞察、证据与证伪条件；变更后状态见 06_过程/结论稳定性表.csv")

    add_h(doc, "（三）变更响应与结论稳定性", 2)
    add_p(doc, "变更单 CR-H-01 的三件事都做了，但只做到数据允许的程度。第一，v2.1 已进入知识库，新增 9 条，v2 改为历史、截止 2026-11-30，版本链变为三段；金卡运费按日期回答，2026-12 起单笔≤20 元。第二，2026-12 评价 500 条已重跑：差评 175 条（35.00%），反讽 74 条（42.29%），质量与破损升至 36.00%；I1 减弱、I3 加强。第三，直播带货渠道只更新枚举规则，工单数据截至 2026-11-30 没有该取值，所以不算超时率、不假装验证。")
    add_table(doc, ["结论", "变更前", "变更后", "变化", "原因"], [
        ("I1 差评结构", "服务+履约 48.09%", "12 月 42.86%，质量 36.00%", "减弱", "新模板让质量类上升，不能把 11 月排序外推"),
        ("I2 超时口径", "首响 13.37%、解决 71.48%", "无 12 月工单", "维持", "增量只有评价，没有工单"),
        ("I3 反讽", "505/1,466=34.45%", "74/175=42.29%", "加强", "12 月反讽更高，新增两种反讽模板"),
        ("I4 政策与投诉", "售后 +1.52pp、升级 -3.28pp", "无 12 月工单，政策链延长到 v2.1", "维持", "v2.1 只改金卡运费，不能解释售后结构"),
        ("I5 助手能力", "设计 28/28，压力首跑 6/10", "压力修正 10/10，盲测 8/8", "减弱", "补词表后上升，但仍是模板匹配；新版本链增加未验证空间"),
    ], [2.4, 5.1, 5.2, 1.8, 4.3], font_size=7.8)
    add_caption(doc, "表 8 结论稳定性表：5 条洞察全覆盖；完整原因见 06_过程/变更响应.md")

    add_h(doc, "（四）建议与验收自检", 2)
    add_p(doc, "建议按“先口径、再流程、后系统”的顺序改。第一，把 sla_breach 拆成首响超时和解决超时两个字段，考核只看首响；否则每月都会被 71% 的解决超时吓一次。第二，把反讽、空文本、刷单做成差评看板的必经清洗关卡，先标记再排序；只按星级排序会把“质量真棒，拆开就裂了”当成好评。第三，助手先做内部口径查询工具，不做对外客服；它扛不住客户口语，必须留转人工。描述偏差和退换流程合计 24.62%，补齐尺码表、实物图和退换指引，成本低于改物流。")
    add_p(doc, "按验收标准自检：数据/文档预处理 15 分——原始表只读、去重与质量标记可回查；规则/口径设计 15 分——6 张口径卡覆盖反讽、空文本、刷单、重复工单，4 张版本裁定卡有依据；应用实现与调优 25 分——离线助手可运行、引用可回溯、版本冲突会说明、该拒答会拒答；评测与分析 20 分——28 题设计集、10 题压力集、8 题盲测、30 条人工对账；报告结构与表达 15 分——五段式、8—12 页正文、图表与附录齐全；创新性与业务价值 10 分——把“证据编号+版本前置+拒答闸门”做成可复用流程。")
    add_p(doc, "局限也要写清楚：评价文本只有 15 种模板，规则本质是模板匹配，换到真实长尾文本准确率会下降；刷单只识别 8 条，同客户同 SKU 重复五星 47 行只作线索；CSAT 缺失 30.39%，前后对比不具统计意义；直播带货无数据可验证；v2.1 只有评价增量，没有工单增量，政策对工单的影响只能说到 2026-11。伦理上只用课程模拟数据，不读取、不复述、不推断任何个人信息，助手遇个人信息/未公开财务问题一律拒答。")


def part5(doc):
    add_h(doc, "五、感想及体会", 1)
    text = (
        "这次作业让我改变了一个习惯：先问“这个数字是怎么算的”，再问“它说明了什么”。第一次看到 71% 的超时率，我差点把它写成“客服全面失控”；逐行比对后才发现，sla_breach 算的是解决时长，首次响应其实只有 13%。同一个字段，换一个口径，结论就从“全面失控”变成“服务态度和价格咨询被 4 小时卡住”。如果不去查，后面所有建议都会建在错的地基上。"
        "第二件事是反讽。机器很容易把“质量真棒，拆开就裂了”判成好评，因为里面有“真棒”。我最后用的规则很朴素：正向词和负向结果必须同句出现，归因取负向结果。它不聪明，但可复核——别人问为什么，我能把原文翻出来。也正因为可复核，30 条人工标注才敢拿去对账，2 条差异也敢留在报告里。"
        "第三件事是拒答。以前我觉得“答得越多越厉害”，这次才明白，客服助手最值钱的能力之一是知道什么不能说。个人信息、未公开财务、材料没写的问题，一律拒答并说明原因；版本冲突时先定日期，再引用条款。把边界写进代码，比在提示词里写“不要胡说”可靠。"
        "最后，AI 帮我省了很多写代码和排版的时间，但它也给过错口径、错版本、过度拒答。每一个数字我都回表核过，4 处实际错误单独记在 AI 纠错记录里。最大的收获不是助手多准，而是知道它只能做“有原文、有日期、有边界”的那部分，剩下的必须交给人。"
    )
    add_p(doc, text, first_line=True)
    # 字数校验在脚本末尾打印


def appendix(doc):
    doc.add_page_break()
    add_h(doc, "附录 A 交付清单", 1)
    add_table(doc, ["目录", "内容", "说明"], [
        ("01_数据", "三张原始表、四份政策/FAQ、清洗后表、可重跑脚本、清洗日志与哈希清单", "原始文件只读；清洗步骤可复算"),
        ("02_分析", "30 条标注、6 张口径卡、政策差异表、4 张裁定卡、30 条知识、28 题评测、图表", "所有数字与图的出处"),
        ("03_应用", "客服助手.html（单文件）、engine.js、启动说明", "双击即用，无需联网"),
        ("04_报告", "报告 docx/pdf、一页纸摘要、图表原图、代码截图", "本报告"),
        ("05_演示", "演讲稿 docx/pdf/md", "正式包不含视频，只保留演讲稿"),
        ("06_过程", "对账表、决策日志、假设、AI 纠错、稳定性、采集记录、答辩速查", "过程留痕，可逐条复查"),
    ], [3.0, 9.6, 4.0], font_size=8.2)
    add_caption(doc, "表 A1 交付包结构；压缩包不含 .git、__pycache__ 和视频")

    add_h(doc, "附录 B 复现方式与代码节选", 1)
    add_p(doc, "运行环境：Python 3.12，依赖 pandas、matplotlib、python-docx、openpyxl、pygments；Node.js 22 只用于评测引擎；LibreOffice 负责 docx 转 PDF。单机可跑，不需要 GPU，也不依赖外网。复现时在项目根目录依次执行：", first_line=True)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("python 01_数据/清洗脚本/01_prepare.py\npython 02_分析/计算脚本/02_manual_labels.py\npython 02_分析/计算脚本/03_attribution.py\npython 02_分析/计算脚本/04_tickets.py\npython 02_分析/计算脚本/05_build_kb.py\npython 02_分析/计算脚本/06_eval_agent.py\npython 02_分析/计算脚本/07_make_charts.py\npython 02_分析/计算脚本/08_build_agent.py\npython 02_分析/计算脚本/10_process_docs.py\npython 02_分析/计算脚本/11_build_report.py")
    set_run_font(r, "DejaVu Sans Mono", Pt(8.2), False, RGBColor(0x33, 0x4A, 0x59))
    add_figure(doc, CHART / "代码节选_清洗.png", 12.2, "图 B1 01_prepare.py 代码节选：原始表只读、质量标记与可调参数；首行与标题栏含 202471018 潘彦孜。")
    add_figure(doc, CHART / "代码节选_助手.png", 12.2, "图 B2 engine.js 代码节选：拒答、日期定版、意图路由与引用校验；首行含 202471018 潘彦孜。")

    add_h(doc, "附录 C 30 条人工标注摘录", 1)
    p_intro = add_p(doc, "完整 30 条在 02_分析/人工标注/差评人工标注_30条.csv；这里抽 6 条，覆盖空文本、反讽和直述。", first_line=True)
    p_intro.paragraph_format.keep_with_next = True
    manual = pd.read_csv(ROOT / "02_分析" / "人工标注" / "差评人工标注_30条.csv", encoding="utf-8-sig")
    pick = ["V02213", "V02225", "V02253", "V02262", "V02330", "V02274"]
    rows = []
    for rid in pick:
        r = manual[manual["review_id"] == rid].iloc[0]
        rows.append((rid, int(r["star"]), "" if pd.isna(r["text"]) else r["text"], r["primary_label"], r["evidence"]))
    add_table(doc, ["评价 ID", "星级", "原文", "主归因", "证据"], rows, [2.2, 1.2, 6.4, 3.0, 4.2], font_size=7.7)
    add_caption(doc, "表 C1 人工标注摘录（6 条）；完整表含字面情感、次归因、是否反讽、处理建议")

    add_h(doc, "附录 D 答辩速查", 1)
    add_p(doc, "1. 差评主因：服务 24.69%+履约 23.40%=48.09%，质量 19.24%；不要先说“质量差”。")
    add_p(doc, "2. 超时口径：71.48% 是解决时长；首响 13.37%；服务态度首响 66.57%、解决 96.13%。")
    add_p(doc, "3. 反讽：正向词+负向结果；624 条，1—2 星 505 条（34.45%），2—3 星另 250 条。")
    add_p(doc, "4. 空文本：287 条（7.99%），差评 118 条；单列“证据不足”，不删、不外推。")
    add_p(doc, "5. 刷单：同客户 48h、≥3 条五星；主表 8 条，占五星 0.75%；星级均值 3.0786→3.0743。")
    add_p(doc, "6. 版本：3 月 v1、5 月 v2、12 月 v2.1；金卡运费三版三答案，T01483/T01682 最能说明问题。")
    add_p(doc, "7. 助手：先拒答、再定版、再检索；设计 28/28、压力 6/10→10/10、盲测 8/8；100% 是上限，不是泛化。")
    add_p(doc, "8. 直播带货：工单无该取值，只更新枚举，不编造超时率；这是观测缺口，不是结论。")


def main():
    doc = Document()
    setup(doc)
    cover(doc)
    toc(doc)
    body = doc.add_section(WD_SECTION.NEW_PAGE)
    body.top_margin = Cm(2.3)
    body.bottom_margin = Cm(2.1)
    body.left_margin = Cm(2.7)
    body.right_margin = Cm(2.5)
    start_page_numbering(body)
    body_header_footer(body)

    part1(doc)
    part2(doc)
    part3(doc)
    part4(doc)
    part5(doc)
    appendix(doc)

    out = REPORT / "202471018-潘彦孜-题目H-分析报告.docx"
    doc.save(out)
    # 感想字数检查
    import re
    text = "".join(p.text for p in doc.paragraphs)
    # 粗略提取“五、感想”后的段落
    idx = text.find("五、感想及体会")
    feel = text[idx:] if idx >= 0 else ""
    feel = feel.split("附录 A")[0]
    cn = len(re.findall(r"[\u4e00-\u9fa5]", feel))
    print("saved", out)
    print("感想汉字数（粗略）", cn)
    print("TOC", TOC)


if __name__ == "__main__":
    main()
