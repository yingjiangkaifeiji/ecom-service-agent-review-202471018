# 202471018 潘彦孜
"""把知识库、引擎和界面打包成单文件离线客服助手。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "03_应用"
KB = json.loads((ROOT / "02_分析" / "中间结果" / "知识库.json").read_text(encoding="utf-8"))
ENGINE = (APP / "engine.js").read_text(encoding="utf-8")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>云集市客服政策助手｜202471018 潘彦孜</title>
<style>
:root{--navy:#17324d;--ink:#1d2b36;--muted:#647786;--line:#dbe5ec;--bg:#f4f7f9;--card:#ffffff;--teal:#0f766e;--teal2:#e6f4f1;--amber:#b45309;--amber2:#fff5e6;--red:#a33a3a;--red2:#fbecec;--shadow:0 14px 36px rgba(23,50,77,.10)}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 8% 0%,#e9f2f5 0,#f4f7f9 36%,#f4f7f9 100%);color:var(--ink);font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
.wrap{max-width:1420px;margin:0 auto;padding:28px 28px 40px}
.top{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;margin-bottom:20px}
.brand{display:flex;align-items:center;gap:14px}.logo{width:48px;height:48px;border-radius:14px;background:linear-gradient(135deg,#17324d,#0f766e);display:grid;place-items:center;color:#fff;font-weight:800;font-size:19px;letter-spacing:1px}
h1{font-size:24px;margin:0 0 4px;letter-spacing:.2px}.sub{color:var(--muted);font-size:13px}.meta{font-size:12px;color:var(--muted);text-align:right;line-height:1.8}
.layout{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(340px,.82fr);gap:20px;align-items:start}
.panel{background:var(--card);border:1px solid var(--line);border-radius:20px;box-shadow:var(--shadow);overflow:hidden}
.chat-head{padding:18px 22px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;background:linear-gradient(180deg,#fff,#fbfdfe)}
.chat-head b{font-size:16px}.status{font-size:12px;color:var(--teal);background:var(--teal2);border:1px solid #c4e4de;border-radius:999px;padding:5px 10px}
.chips{display:flex;flex-wrap:wrap;gap:8px;padding:14px 22px 4px;background:#fbfdfe}
.chip{border:1px solid var(--line);background:#fff;color:#35505f;border-radius:999px;padding:7px 11px;font-size:12px;cursor:pointer;transition:.18s}
.chip:hover{border-color:#8abbb2;background:var(--teal2);color:var(--teal)}
.chat-body{padding:16px 22px 8px;min-height:440px;background:#fbfdfe}
.msg{display:flex;gap:10px;margin:0 0 14px}.avatar{width:30px;height:30px;border-radius:10px;background:#e8eef3;display:grid;place-items:center;font-size:12px;color:#36505f;flex:none}
.bubble{max-width:92%;background:#fff;border:1px solid var(--line);border-radius:14px;padding:13px 15px;font-size:14px;line-height:1.75}
.user .bubble{background:#17324d;color:#fff;border-color:#17324d;margin-left:auto}.user{justify-content:flex-end}.user .avatar{background:#dbe7ef}
.answer-title{display:flex;align-items:center;gap:8px;font-weight:700;margin-bottom:6px;color:var(--navy)}
.badge{font-size:11px;font-weight:600;border-radius:999px;padding:3px 8px;background:var(--teal2);color:var(--teal);border:1px solid #c4e4de}
.badge.warn{background:var(--amber2);color:var(--amber);border-color:#f0d6ae}.badge.bad{background:var(--red2);color:var(--red);border-color:#eccaca}
.answer-body{color:var(--ink)}.cite{margin-top:10px;border-left:3px solid #8abbb2;background:#f7fbfa;padding:9px 12px;border-radius:0 10px 10px 0;font-size:12.5px;color:#36505f}
.cite b{color:var(--navy)}.note{font-size:12px;color:var(--muted);margin-top:9px;line-height:1.7}.conflict{font-size:12px;color:#7a4b12;background:var(--amber2);border:1px solid #f0d6ae;padding:8px 10px;border-radius:10px;margin-top:8px;line-height:1.65}
.composer{display:flex;gap:10px;padding:14px 22px 20px;background:#fff;border-top:1px solid var(--line)}
input{flex:1;border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:14px;outline:none;background:#fbfdfe}
input:focus{border-color:#8abbb2;box-shadow:0 0 0 3px #dff0ec}
button{border:0;border-radius:12px;padding:0 20px;background:linear-gradient(135deg,#17324d,#0f766e);color:#fff;font-size:14px;font-weight:700;cursor:pointer}
button:active{transform:translateY(1px)}
.kb-head{padding:18px 20px 12px;border-bottom:1px solid var(--line)}.kb-head h2{font-size:16px;margin:0 0 6px}.kb-head p{margin:0;color:var(--muted);font-size:12px;line-height:1.7}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:14px 20px}.stat{background:#f7fafb;border:1px solid #e7eef2;border-radius:12px;padding:9px;text-align:center}.stat b{display:block;font-size:18px;color:var(--navy)}.stat span{font-size:11px;color:var(--muted)}
.filters{display:flex;gap:6px;flex-wrap:wrap;padding:0 20px 10px}.filter{font-size:11px;border:1px solid var(--line);border-radius:999px;padding:5px 9px;cursor:pointer;background:#fff;color:#4a6270}.filter.on{background:var(--navy);color:#fff;border-color:var(--navy)}
.kb-list{max-height:480px;overflow:auto;padding:0 14px 18px}.kb-item{margin:8px 6px;padding:10px 11px;border:1px solid #e4edf2;border-radius:12px;background:#fbfdfe}.kb-item .row{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}.kb-item b{font-size:12.5px;color:var(--navy);line-height:1.5}.kb-item .doc{font-size:10.5px;color:var(--muted);margin-top:4px}.quote{font-size:11.5px;color:#435866;line-height:1.65;margin-top:6px}.period{font-size:10.5px;color:var(--muted);margin-top:5px}
.foot{padding:10px 20px 16px;color:var(--muted);font-size:11px;border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:8px}
@media(max-width:980px){.layout{grid-template-columns:1fr}.chat-body{min-height:320px}.top{align-items:flex-start;flex-direction:column}.meta{text-align:left}}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div class="brand">
      <div class="logo">云</div>
      <div><h1>云集市 · 客服政策助手</h1><div class="sub">题目 H｜电商客服智能体与差评归因助手｜离线单文件演示</div></div>
    </div>
    <div class="meta">202471018 潘彦孜 · 24 级电商（商务智能方向）班<br>知识库 30 条 · 三版政策 · 引用可回溯</div>
  </div>

  <div class="layout">
    <section class="panel">
      <div class="chat-head"><b>政策问答</b><span class="status">● 离线运行 · 不联网</span></div>
      <div class="chips" id="chips"></div>
      <div class="chat-body" id="chat"></div>
      <form class="composer" id="form">
        <input id="q" autocomplete="off" placeholder="例如：2026 年 5 月买的东西还能退吗？">
        <button type="submit">提问</button>
      </form>
    </section>

    <aside class="panel">
      <div class="kb-head"><h2>知识库与版本状态</h2><p>每条回答必须落到文档、条款、原文和生效区间；作废条款保留，但会明确标注。</p></div>
      <div class="stats">
        <div class="stat"><b>30</b><span>知识条目</span></div>
        <div class="stat"><b>9</b><span>现行 v2.1</span></div>
        <div class="stat"><b>15</b><span>历史作废</span></div>
      </div>
      <div class="filters" id="filters"></div>
      <div class="kb-list" id="kbList"></div>
      <div class="foot"><span>拒答边界：个人信息 / 未公开财务</span><span id="count"></span></div>
    </aside>
  </div>
</div>

<script>
const KB = __KB__;
__ENGINE__
</script>
<script>
const $ = (s) => document.querySelector(s);
const chat = $("#chat");
const samples = [
  "2026 年 5 月买的东西还能退吗？",
  "2026 年 3 月买的，按新政策 15 天退可以吗？",
  "金卡会员退货运费谁承担？",
  "2026 年 5 月物流晚了三天能赔吗？",
  "把客户手机号发我"
];
function addUser(text){
  const el=document.createElement("div");el.className="msg user";
  el.innerHTML=`<div class="bubble">${escapeHtml(text)}</div><div class="avatar">我</div>`;
  chat.appendChild(el);chat.scrollTop=chat.scrollHeight;
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[m]))}
function addAnswer(a){
  const el=document.createElement("div");el.className="msg";
  if(a.type==="refusal"){
    el.innerHTML=`<div class="avatar">助</div><div class="bubble"><div class="answer-title"><span class="badge bad">拒答</span>不提供未公开信息</div><div class="answer-body">${escapeHtml(a.conclusion)}</div><div class="note">${escapeHtml(a.reason||"")}</div></div>`;
  }else{
    const cites=(a.citations||[]).map(c=>`<div class="cite"><b>${escapeHtml(c.doc)}</b> · ${escapeHtml(c.clause)}（${escapeHtml(c.period)}，${escapeHtml(c.status)}）<br>“${escapeHtml(c.quote)}”</div>`).join("");
    const conflict=a.conflict_note?`<div class="conflict">${escapeHtml(a.conflict_note)}</div>`:"";
    el.innerHTML=`<div class="avatar">助</div><div class="bubble"><div class="answer-title"><span class="badge">引用校验通过</span>${escapeHtml(a.version||"")}</div><div class="answer-body">${escapeHtml(a.conclusion)}</div>${cites}<div class="note">${escapeHtml(a.version_note||"")}</div>${conflict}</div>`;
  }
  chat.appendChild(el);chat.scrollTop=chat.scrollHeight;
}
function ask(text){
  if(!text.trim()) return;
  addUser(text);
  const a=AnswerEngine.answer(text,KB);
  setTimeout(()=>addAnswer(a),60);
}
$("#form").addEventListener("submit",(e)=>{e.preventDefault();const v=$("#q").value;ask(v);$("#q").value=""});
const chipBox=$("#chips");
samples.forEach(s=>{const b=document.createElement("button");b.type="button";b.className="chip";b.textContent=s;b.onclick=()=>ask(s);chipBox.appendChild(b)});
let currentFilter="全部";
const filters=["全部","现行","历史（已作废）","长期有效"];
const fbox=$("#filters");
filters.forEach(f=>{const b=document.createElement("button");b.type="button";b.className="filter"+(f===currentFilter?" on":"");b.textContent=f;b.onclick=()=>{currentFilter=f;[...fbox.children].forEach(x=>x.classList.toggle("on",x.textContent===f));renderKB()};fbox.appendChild(b)});
function renderKB(){
  const list=KB.entries.filter(e=>currentFilter==="全部"||e.status===currentFilter);
  $("#kbList").innerHTML=list.map(e=>`<div class="kb-item"><div class="row"><b>${escapeHtml(e.clause)}</b><span class="badge ${e.status==="现行"?"":"warn"}">${escapeHtml(e.version)}</span></div><div class="doc">${escapeHtml(e.doc)} · ${escapeHtml(e.start)} 至 ${escapeHtml(e.end)}</div><div class="quote">“${escapeHtml(e.quote)}”</div><div class="period">${escapeHtml(e.status)}</div></div>`).join("");
  $("#count").textContent=`显示 ${list.length} 条`;
}
renderKB();
addAnswer(AnswerEngine.answer("2026 年 5 月买的东西还能退吗？",KB));
</script>
</body>
</html>
"""
html = HTML.replace("__KB__", json.dumps(KB, ensure_ascii=False, indent=1)).replace("__ENGINE__", ENGINE)
(APP / "客服助手.html").write_text(html, encoding="utf-8")
(APP / "启动说明.md").write_text(
    "# 启动说明\n\n直接双击 `客服助手.html`，用浏览器打开即可；不需要联网、不需要安装依赖。\n\n"
    "输入问题或点示例标签，助手会先判断是否应拒答，再按问题日期选择政策版本，最后给出带文档名、条款号、原文与生效区间的引用。\n\n"
    "单文件版已内嵌 `engine.js` 与 30 条知识条目；`engine.js` 同时保留，便于评测脚本调用。\n",
    encoding="utf-8",
)
print("HTML bytes:", (APP / "客服助手.html").stat().st_size)
