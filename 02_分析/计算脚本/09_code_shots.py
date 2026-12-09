# 202471018 潘彦孜
"""生成两张带姓名学号标识的代码节选截图，供报告附录使用。"""
from __future__ import annotations

from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import JavascriptLexer, PythonLexer
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "04_报告" / "图表"
OUT.mkdir(parents=True, exist_ok=True)


def code_block(path: Path, start: int, end: int, title: str, lexer) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    snippet = "\n".join(lines[start - 1:end])
    body = highlight(snippet, lexer, HtmlFormatter(nowrap=True))
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
body{{margin:0;background:#eef3f6;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}}
.card{{margin:26px;background:#fff;border:1px solid #d7e2e9;border-radius:16px;overflow:hidden;box-shadow:0 12px 30px rgba(23,50,77,.12)}}
.head{{background:#17324d;color:#fff;padding:14px 22px;display:flex;justify-content:space-between;gap:16px;align-items:center}}
.head b{{font-size:15px;letter-spacing:.2px}}.head span{{font-size:12px;color:#b9cedd}}
pre{{margin:0;padding:20px 24px;background:#fbfdfe;font-family:"JetBrains Mono","DejaVu Sans Mono",monospace;font-size:13px;line-height:1.72;color:#243746;overflow:hidden}}
.lineno{{color:#9aabb7;user-select:none;display:inline-block;width:2.4em;text-align:right;margin-right:16px}}
{HtmlFormatter(style="friendly").get_style_defs('.card')}
</style></head><body><div class="card"><div class="head"><b>{title}</b><span>202471018 潘彦孜 · 课程作业原始代码节选</span></div><pre>{body}</pre></div></body></html>"""


def render(html: str, out: Path) -> None:
    tmp = out.with_suffix(".html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium")
        page = b.new_page(viewport={"width": 1600, "height": 950}, device_scale_factor=2)
        page.goto(tmp.as_uri())
        page.wait_for_timeout(200)
        page.screenshot(path=str(out), full_page=True)
        b.close()
    tmp.unlink(missing_ok=True)


def main() -> None:
    clean = ROOT / "01_数据" / "清洗脚本" / "01_prepare.py"
    engine = ROOT / "03_应用" / "engine.js"
    render(code_block(clean, 1, 44, "代码节选 A｜01_prepare.py：数据校验与质量标记", PythonLexer()), OUT / "代码节选_清洗.png")
    render(code_block(engine, 1, 48, "代码节选 B｜engine.js：拒答、定版与引用校验", JavascriptLexer()), OUT / "代码节选_助手.png")
    print("code shots done")


if __name__ == "__main__":
    main()
