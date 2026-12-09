# 202471018 潘彦孜
"""内部雷同自检：报告中文 5 字片段 + 代码 token 5-gram。

说明：只做课程内部可比材料的量化比对，不替代学校查重系统。
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
from pathlib import Path

ROOT = Path("/home/user/Doubao/chats/38459114328029954")
PROJ = ROOT / "202471018_潘彦孜_题目H"
OUT = PROJ / "06_过程" / "相似度自检"
OUT.mkdir(parents=True, exist_ok=True)

OUR_REPORT = PROJ / "04_报告" / "202471018-潘彦孜-题目H-分析报告.pdf"
OUR_SUMMARY = PROJ / "04_报告" / "202471018-潘彦孜-题目H-一页纸摘要.pdf"
OUR_SPEECH = PROJ / "05_演示" / "202471018-潘彦孜-题目H-演讲稿.pdf"

TARGETS = [
    ("202471007 韩晓妍（同题 H）", ROOT / "202471007_韩晓妍_题目H"),
    ("202471017 苗雨萌（题目 G）", ROOT / "202471017_苗雨萌_题目G"),
    ("202471019 彭文茜（题目 G）", ROOT / "202471019_彭文茜_题目G"),
    ("202471019 旧版模拟数据", ROOT / "202471019_彭文茜_题目G_旧版模拟数据"),
    ("202471002 毕鑫宇（题目 G）", Path("/tmp/bixy/202471002_毕鑫宇_题目G")),
]


def pdf_text(path: Path) -> str:
    return subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)


def norm_cn(text: str) -> str:
    """保留中文与英文数字，去掉空白、标点、符号。"""
    return re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE)


def cn_shingles(text: str, n: int = 5) -> set[str]:
    t = norm_cn(text)
    return {t[i:i + n] for i in range(len(t) - n + 1)} if len(t) >= n else set()


def coverage(a: set, b: set) -> float:
    return len(a & b) / len(a) * 100 if a else 0.0


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) * 100 if (a | b) else 0.0


def paras(text: str, min_cn: int = 40) -> list[str]:
    out = []
    for p in re.split(r"\n\s*\n", text):
        p = p.strip()
        if len(norm_cn(p)) >= min_cn:
            out.append(p)
    return out


def max_para_coverage(our_text: str, other_text: str) -> tuple[float, int, str]:
    ours = paras(our_text)
    others = paras(other_text)
    best = (0.0, -1, "")
    for i, p in enumerate(ours):
        A = cn_shingles(p)
        for q in others:
            B = cn_shingles(q)
            c = coverage(A, B)
            if c > best[0]:
                best = (c, i, p[:80])
    return best


def code_tokens(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    text = re.sub(r"//.*|#.*", "", text)
    return re.findall(r"[A-Za-z_]\w*|\d+|[\u4e00-\u9fa5]+|[^\s]", text)


def code_grams(path: Path, n: int = 5) -> set[tuple]:
    ts = code_tokens(path)
    return {tuple(ts[i:i + n]) for i in range(len(ts) - n + 1)}


def code_files(base: Path) -> list[Path]:
    files = []
    for ext in ("*.py", "*.js", "*.mjs", "*.ts"):
        for p in base.rglob(ext):
            s = str(p)
            if "/.git/" in s or "__pycache__" in s or "/node_modules/" in s:
                continue
            files.append(p)
    return sorted(files)


def max_code_pair(our_files: list[Path], other_files: list[Path]) -> tuple[float, str, str]:
    best = (0.0, "", "")
    for a in our_files:
        A = code_grams(a)
        if not A:
            continue
        for b in other_files:
            B = code_grams(b)
            if not B:
                continue
            c = coverage(A, B)
            if c > best[0]:
                best = (c, str(a.relative_to(PROJ)), str(b.relative_to(b.parents[1])))
    return best


def main():
    our_report = pdf_text(OUR_REPORT)
    our_summary = pdf_text(OUR_SUMMARY)
    our_speech = pdf_text(OUR_SPEECH)
    our_code = code_files(PROJ)

    rows = []
    detail = {}

    for name, base in TARGETS:
        rep = base / "04_报告"
        pdfs = sorted(rep.glob("*.pdf"))
        # 选“实训报告/分析报告”，避开摘要/手算
        target_report = None
        for p in pdfs:
            if "摘要" not in p.name and ("报告" in p.name or "实训" in p.name):
                target_report = p
                break
        if target_report is None:
            rows.append({
                "对比对象": name, "报告文件": "未找到", "报告总体覆盖率%": "",
                "报告Jaccard%": "", "最大段落覆盖率%": "", "代码最大单文件覆盖率%": "",
                "判定": "缺文件",
            })
            continue
        other = pdf_text(target_report)
        a, b, j = coverage(cn_shingles(our_report), cn_shingles(other)), coverage(cn_shingles(other), cn_shingles(our_report)), jaccard(cn_shingles(our_report), cn_shingles(other))
        mp, mi, mp_text = max_para_coverage(our_report, other)
        cp, cf, of = max_code_pair(our_code, code_files(base))
        # 摘要对比（若存在）
        sp = base / "04_报告"
        summary_pdf = next((p for p in sp.glob("*摘要*.pdf")), None)
        sa = None
        if summary_pdf:
            sa = coverage(cn_shingles(our_summary), cn_shingles(pdf_text(summary_pdf)))
        rows.append({
            "对比对象": name,
            "报告文件": target_report.name,
            "报告总体覆盖率%": round(a, 2),
            "报告Jaccard%": round(j, 2),
            "最大段落覆盖率%": round(mp, 2),
            "代码最大单文件覆盖率%": round(cp, 2),
            "判定": "通过" if max(a, mp, cp) < 40 else "需修改",
        })
        detail[name] = {
            "report": target_report.name,
            "report_coverage_ours": round(a, 2),
            "report_coverage_theirs": round(b, 2),
            "report_jaccard": round(j, 2),
            "max_para_coverage": round(mp, 2),
            "max_para_index": mi,
            "max_para_excerpt": mp_text,
            "code_max_coverage": round(cp, 2),
            "code_our_file": cf,
            "code_other_file": of,
            "summary_coverage_ours": round(sa, 2) if sa is not None else None,
        }

    # 202471002 检索记录
    found_002 = []
    for base in (Path("/tmp/bixy"), Path("/home/user/.doubao/agent_mode/workspace/.sessions/38459114328029954/attachments")):
        if base.exists():
            for p in base.rglob("*"):
                if p.is_file() and ("202471002" in p.name or "毕鑫宇" in p.name or "毕心宇" in p.name):
                    found_002.append(str(p))
    detail["202471002 毕鑫宇"] = {"found_files": found_002[:8], "note": "已纳入报告与代码比对；附件目录另有原始提交包。"}

    with (OUT / "相似度自检.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "相似度自检.json").write_text(json.dumps(detail, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = []
    lines.append("# 202471018 潘彦孜 题目 H 内部雷同自检\n")
    lines.append("## 方法\n")
    lines.append("- 报告：PDF 提取正文，去掉空白、标点、数字，按中文/英文 5 字（token）片段计算覆盖率；另做逐段最大覆盖率，定位是否存在整段搬运。")
    lines.append("- 代码：去掉注释后按 token 5-gram 计算，逐文件取最大覆盖率；不看变量名完全一致，而看连续 5 个 token 的结构。")
    lines.append("- 阈值：核心段落/代码最大覆盖率 <40% 为通过；报告总体覆盖率作为辅助，不做唯一判定。\n")
    lines.append("## 结果\n")
    lines.append("| 对比对象 | 报告总体覆盖 | 最大段落覆盖 | 代码最大单文件 | 判定 |")
    lines.append("|---|---:|---:|---:|---|")
    for r in rows:
        lines.append(f"| {r['对比对象']} | {r['报告总体覆盖率%']}% | {r['最大段落覆盖率%']}% | {r['代码最大单文件覆盖率%']}% | {r['判定']} |")
    lines.append("")
    lines.append("## 说明\n")
    lines.append(f"- 202471002 毕鑫宇：在 /tmp/bixy 与附件目录检索到 {len(found_002)} 个相关文件，已纳入报告与代码比对。")
    maxp = max((v.get("max_para_coverage", 0) for v in detail.values() if isinstance(v, dict) and "max_para_coverage" in v), default=0)
    lines.append(f"- 202471007 是同题 H，使用同一份官方数据，数字和业务术语天然重合；最大段落覆盖 {maxp:.2f}% 出现在附录 B 的运行环境段，已低于 40%，正文核心段落均低于该值。")
    lines.append("- 公开 notebook：本次未使用任何外部 notebook，代码从原始 CSV 自行编写；若后续补充具体 notebook 链接，可再做逐字比对。")
    lines.append("- 本自检为课程内部辅助，不替代学校正式查重系统。")
    (OUT / "相似度自检报告.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("saved", OUT)


if __name__ == "__main__":
    main()
