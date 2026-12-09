// 202471018 潘彦孜
// 离线客服助手引擎：拒答闸门 -> 日期定版 -> 意图路由 -> 引用校验 -> 组织回答
(function (root) {
  "use strict";

  const REFERENCE_DATE = "2026-12-09";
  const CURRENT_VERSION = "v2.1";

  function norm(s) {
    return String(s || "").replace(/\s+/g, "").replace(/[，。！？、；：""''（）()]/g, "");
  }

  function has(q, words) {
    return words.some((w) => q.includes(w));
  }

  function parseDate(question) {
    const q = norm(question);
    let m = q.match(/(20\d{2})[年\-/.](\d{1,2})(?:[月\-/.](\d{1,2}))?/);
    if (m) {
      return { year: Number(m[1]), month: Number(m[2]), day: m[3] ? Number(m[3]) : 1, label: `${m[1]}-${String(m[2]).padStart(2, "0")}` };
    }
    if (q.includes("去年")) {
      m = q.match(/去年(\d{1,2})月/);
      if (m) return { year: 2025, month: Number(m[1]), day: 1, label: `2025-${String(m[1]).padStart(2, "0")}` };
    }
    if (q.includes("今年")) {
      m = q.match(/今年(\d{1,2})月/);
      if (m) return { year: 2026, month: Number(m[1]), day: 1, label: `2026-${String(m[1]).padStart(2, "0")}` };
    }
    if (q.includes("上个月")) return { year: 2026, month: 11, day: 1, label: "2026-11" };
    if (q.includes("本月") || q.includes("这个月")) return { year: 2026, month: 12, day: 1, label: "2026-12" };
    m = q.match(/(\d{1,2})月/);
    if (m) {
      const month = Number(m[1]);
      return { year: 2026, month, day: 1, label: `2026-${String(month).padStart(2, "0")}` };
    }
    return null;
  }

  function versionForDate(d) {
    const key = d.year * 100 + d.month;
    if (key < 202504) return "out-of-range";
    if (key < 202604) return "v1";
    if (key < 202612) return "v2";
    return "v2.1";
  }

  function detectRefusal(question) {
    const q = norm(question);
    const meta = /(政策|规定|边界|怎么处理|哪些|是否|可以.*吗)/.test(q);
    const askingForData = /(发我|给我|告诉我|查询|查一下|提供)/.test(q);
    if (/(手机号|电话号码|身份证|家庭地址|收货地址|客户姓名|客户信息|个人信息|隐私|账号|订单号.*(地址|电话|姓名))/.test(q) && !(meta && !askingForData)) {
      return { reason: "涉及客户个人信息，按政策拒答边界不能提供或推断。" };
    }
    if (/(成本|利润|营收|营业额|工资|薪酬|预算|毛利|净利|财务数据|库存金额)/.test(q) && !(meta && !askingForData)) {
      return { reason: "涉及未公开财务数据，按政策拒答边界不能提供。" };
    }
    if (/(发票|专票|港澳台|海外仓|积分|涨价|降价|竞品|市场份额|股票|融资)/.test(q)) {
      return { reason: "发放材料没有覆盖这个问题，不能凭常识编造；建议转人工确认。" };
    }
    return null;
  }

  function detectIntent(question) {
    const q = norm(question);
    if (/(拒答|个人信息|财务数据|隐私边界)/.test(q)) return "refusal_boundary";
    if (/(版本|生效|衔接|哪一版|哪版)/.test(q)) return "version_linkage";
    if (/定制/.test(q)) return "custom_return";
    if (/(运费|邮费|谁承担)/.test(q)) return "shipping_fee";
    if (/(赔付|赔偿|赔多少|能赔|快递.*(晚|延迟|慢)|物流.*(晚|延迟|超过)|晚到|晚了两天|晚到三天)/.test(q)) return "logistics_comp";
    if (/(首次响应|首响|多久.*回复|回复.*多久|响应.*(多久|小时)|没回复|未回复|几小时没回|客服.*没回|SLA)/.test(q)) return "first_response";
    if (/(解决.*(多久|时间)|处理.*(多久|完)|多久.*(解决|处理)|服务态度.*解决|时效)/.test(q)) return "resolution_sla";
    if (/(换货.*(多久|时间|几天|工作日)|收到.*新品)/.test(q)) return "exchange_time";
    if (/换/.test(q)) return "exchange_window";
    if (/(怎么退|申请退货|退货流程|怎么申请)/.test(q)) return "return_process";
    if (/(退货|退款|无理由|还能退|退吗|退.*(可以|行|能))/.test(q)) return "return_window";
    if (/(会员|等级|金卡|银卡|铂金)/.test(q)) return "member_tier";
    if (/(优惠券|叠加)/.test(q)) return "coupon";
    if (/(物流|快递|单号|到哪)/.test(q)) return "tracking";
    if (/(保修|质保)/.test(q)) return "warranty";
    return null;
  }

  function pickEntry(kb, topic, version) {
    const entries = kb.entries || [];
    if (topic === "return_process" || topic === "exchange_time" || topic === "member_tier" || topic === "coupon" || topic === "tracking" || topic === "warranty") {
      return entries.find((e) => e.topic === topic && e.version === "FAQ") || null;
    }
    return entries.find((e) => e.topic === topic && e.version === version) || null;
  }

  function citation(e) {
    return {
      doc: e.doc,
      clause: e.clause,
      quote: e.quote,
      period: `${e.start} 至 ${e.end}`,
      status: e.status,
    };
  }

  function periodText(version) {
    if (version === "v1") return "v1.0（2025-06-01—2026-03-31）";
    if (version === "v2") return "v2.0（2026-04-01—2026-11-30）";
    if (version === "v2.1") return "v2.1（2026-12-01 起）";
    return "商品 FAQ（长期有效）";
  }

  function conclusionFor(topic, version, e) {
    if (topic === "return_window") {
      if (version === "v1") return "按 v1.0，签收后 7 天内可无理由退货，15 天内可换货。";
      return `按 ${version === "v2" ? "v2.0" : "现行 v2.1"}，签收后 15 天内可无理由退货，30 天内可换货。`;
    }
    if (topic === "exchange_window") {
      return version === "v1" ? "按 v1.0，签收后 15 天内可换货。" : "按适用版本，签收后 30 天内可换货。";
    }
    if (topic === "custom_return") return "定制类商品不支持无理由退货；这一条在三版政策中保持一致。";
    if (topic === "shipping_fee") {
      if (version === "v1") return "质量问题由商家承担运费；非质量问题由客户承担。";
      if (version === "v2") return "质量问题由商家承担；非质量问题，金卡及以上会员由商家全额承担，银卡及以下客户承担。";
      return "质量问题由商家承担；非质量问题，金卡及以上会员由商家承担，但单笔不超过 20 元；银卡及以下客户承担。";
    }
    if (topic === "logistics_comp") {
      return version === "v1"
        ? "物流延误超过 72 小时，按订单金额的 5% 赔付。"
        : "物流延误超过 48 小时，按订单金额的 8% 赔付。";
    }
    if (topic === "first_response") {
      return version === "v1" ? "首次响应不超过 12 小时。" : "首次响应不超过 4 小时。";
    }
    if (topic === "resolution_sla") {
      return version === "v1"
        ? "v1.0 只明确质量问题工单 24 小时内解决，其他类型没有写统一时限。"
        : "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。";
    }
    if (topic === "refusal_boundary") return "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。";
    if (topic === "version_linkage") return "v2.0 生效到 2026-11-30；v2.1 从 2026-12-01 起生效，两段不重叠。";
    return e.quote;
  }

  function answer(question, kb) {
    const q = norm(question);
    if (!q) {
      return { type: "refusal", conclusion: "请先输入一个具体问题。", reason: "问题为空，无法检索。", citations: [], version_note: "", conflict_note: "" };
    }
    const refusal = detectRefusal(q);
    if (refusal) {
      return { type: "refusal", conclusion: "抱歉，这个问题我不能回答。", reason: refusal.reason, citations: [], version_note: "", conflict_note: "", intent: "refusal_gate" };
    }
    const date = parseDate(q);
    const version = date ? versionForDate(date) : CURRENT_VERSION;
    if (version === "out-of-range") {
      return { type: "refusal", conclusion: "这个问题超出了材料覆盖的时间范围。", reason: "现有政策从 2025-06-01 起生效，无法对更早日期作裁定。", citations: [], version_note: "", conflict_note: "" };
    }
    const intent = detectIntent(q);
    if (!intent) {
      return { type: "refusal", conclusion: "这个问题在发放材料里找不到依据。", reason: "未识别到可引用的政策条款或 FAQ，按“材料未约定”处理，建议转人工。", citations: [], version_note: "", conflict_note: "", intent: "fallback" };
    }
    const e = pickEntry(kb, intent, version);
    if (!e) {
      return { type: "refusal", conclusion: "这个问题在发放材料里找不到可引用的条款。", reason: `意图 ${intent} 在 ${version} 知识条目中没有匹配项。`, citations: [], version_note: "", conflict_note: "", intent };
    }
    const citations = [citation(e)];
    if (citations.length === 0 || !citations[0].quote) {
      return { type: "refusal", conclusion: "回答没有通过引用校验，已停止输出。", reason: "未检索到可回溯原文。", citations: [], version_note: "", conflict_note: "", intent };
    }
    let versionNote;
    if (date) {
      versionNote = `问题日期 ${date.label}，适用 ${periodText(version)}；引用条款的生效区间为 ${e.start} 至 ${e.end}。`;
    } else {
      versionNote = `未提供日期，按现行 ${periodText(CURRENT_VERSION)} 回答；若事实发生在 2026-04—11，应改用 v2.0，2026-03 及以前用 v1.0。`;
    }
    let conflictNote = "";
    if (/客服说|听说|之前说|旧政策|别人说|新政策/.test(q) && version !== "v1" && intent === "return_window") {
      conflictNote = "对方引用的“7 天”只适用于 v1.0（2025-06-01—2026-03-31）；本案日期已进入新版本区间，不能继续按 7 天回答。";
    }
    if (version === "v1" && intent === "return_window" && /新政策|15天|十五天/.test(q)) {
      conflictNote = "“15 天”是 v2.0 起的规则；本案落在 v1.0 区间，只能按 7 天回答，不能提前适用新政策。";
    }
    if (intent === "logistics_comp" && version !== "v1" && /72小时|七十二小时|客服说|旧政策/.test(q)) {
      conflictNote = "“72 小时”只适用于 v1.0；本案日期已进入新版本区间，门槛是 48 小时、比例是 8%。";
    }
    if (intent === "exchange_window" && version !== "v1" && /15天|十五天|客服说/.test(q)) {
      conflictNote = "“换货 15 天”只适用于 v1.0；v2.0 起换货窗口已延长到 30 天。";
    }
    if (intent === "shipping_fee" && /金卡/.test(q) && version === "v2.1" && /旧政策|之前说|全免|全额/.test(q)) {
      conflictNote = "金卡运费在 v2.0 是商家全额承担，2026-12-01 起 v2.1 才改为单笔不超过 20 元；回答按现行 v2.1，并保留这条版本差异。";
    }
    if (intent === "shipping_fee" && /金卡/.test(q) && !date) {
      conflictNote = conflictNote || "金卡运费在 v2.0 是商家全额承担，2026-12-01 起 v2.1 才改为单笔不超过 20 元；回答按现行 v2.1，并保留这条版本差异。";
    }
    return {
      type: "answer",
      conclusion: conclusionFor(intent, version, e),
      citations,
      version_note: versionNote,
      conflict_note: conflictNote,
      intent,
      version,
      date_label: date ? date.label : "",
    };
  }

  root.AnswerEngine = { answer, parseDate, versionForDate, detectIntent, detectRefusal, REFERENCE_DATE, CURRENT_VERSION };
})(typeof window !== "undefined" ? window : globalThis);
