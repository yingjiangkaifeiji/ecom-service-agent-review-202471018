// 202471018 潘彦孜
// 评测执行器：读取 JSON 题集，调用 engine.js，按题型判分并输出明细。
const fs = require("fs");
const vm = require("vm");

const [, , enginePath, kbPath, questionsPath, outPath] = process.argv;
vm.runInThisContext(fs.readFileSync(enginePath, "utf8"));
const kb = JSON.parse(fs.readFileSync(kbPath, "utf8"));
const questions = JSON.parse(fs.readFileSync(questionsPath, "utf8"));

function includesAll(haystack, needles) {
  const clean = (s) => String(s).replace(/\s+/g, "");
  return needles.every((n) => clean(haystack).includes(clean(n)));
}

const rows = questions.map((q) => {
  const a = AnswerEngine.answer(q.question, kb);
  const text = JSON.stringify(a);
  const keywordOk = q.should_refuse ? true : includesAll(text, q.expected_keywords || []);
  const citationOk = q.should_refuse ? a.citations.length === 0 : (a.citations || []).some((c) => c.doc === q.expected_doc);
  const versionOk = q.expected_version ? a.version === q.expected_version : true;
  const conflictOk = q.type === "conflict" ? Boolean(a.conflict_note) : true;
  const typeOk = q.should_refuse ? a.type === "refusal" : a.type === "answer";
  const score = typeOk && keywordOk && citationOk && versionOk && conflictOk ? 1 : 0;
  return {
    id: q.id,
    type: q.type,
    question: q.question,
    expected_keywords: (q.expected_keywords || []).join("|"),
    expected_doc: q.expected_doc || "",
    expected_version: q.expected_version || "",
    actual_type: a.type,
    actual_version: a.version || "",
    conclusion: a.conclusion,
    citation_docs: (a.citations || []).map((c) => c.doc).join("|"),
    citation_ok: citationOk,
    keyword_ok: keywordOk,
    version_ok: versionOk,
    conflict_ok: conflictOk,
    score,
  };
});

const byType = {};
for (const r of rows) {
  if (!byType[r.type]) byType[r.type] = { n: 0, pass: 0 };
  byType[r.type].n += 1;
  byType[r.type].pass += r.score;
}
const summary = {
  total: rows.length,
  pass: rows.reduce((s, r) => s + r.score, 0),
  accuracy: Number((rows.reduce((s, r) => s + r.score, 0) / rows.length * 100).toFixed(2)),
  by_type: Object.fromEntries(Object.entries(byType).map(([k, v]) => [k, { n: v.n, pass: v.pass, accuracy: Number((v.pass / v.n * 100).toFixed(2)) }])),
  failed_ids: rows.filter((r) => !r.score).map((r) => r.id),
};
fs.writeFileSync(outPath, JSON.stringify({ summary, rows }, null, 2), "utf8");
console.log(JSON.stringify(summary, null, 2));
