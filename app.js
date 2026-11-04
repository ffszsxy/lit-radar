/* ============================================================
   文献雷达 · 前端逻辑
   纯原生 JS，无框架、无构建。状态存在一个普通对象里，改完重渲染。
   ============================================================ */

const P = DATA.papers;
const M = DATA.meta;
const LB = DATA.labels;
const SUM = DATA.summaries;

const CL_ORDER = ["polcomm", "compol", "compcomm", "psy", "gensci"];
const CL_COLOR = {
  polcomm: "#2E5B4E",
  compol: "#3A4A6B",
  compcomm: "#6B5B2E",
  psy: "#6B3A4A",
  gensci: "#4A4A44",
};

/* 状态：所有筛选条件集中在这里 */
const S = {
  clusters: new Set(),
  quartiles: new Set(),
  q: "",
  journal: "all",
  windowMonths: 0,        // 0 = 全部
  oaOnly: false,
  sumOnly: false,
  shown: 120,             // 分页：先渲染 120 条
};

/* ---------------- 工具 ---------------- */
const $ = (id) => document.getElementById(id);
const esc = (s) =>
  String(s == null ? "" : s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

function toast(msg, ms = 4200) {
  const t = $("toast");
  t.innerHTML = msg;
  t.classList.add("on");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.remove("on"), ms);
}

function fmtMonth(ym) {
  const [y, m] = ym.split("-");
  return { num: `${y.slice(2)}.${m}`, label: `${y} 年 ${parseInt(m, 10)} 月` };
}

/* 最近一篇论文的日期作为"今天"的基准，避免用系统时钟导致全站空窗 */
const LATEST = M.last || (P.length ? P[0].d : "");
function monthsAgo(n) {
  if (!LATEST) return "";
  const d = new Date(LATEST + "T00:00:00");
  d.setMonth(d.getMonth() - n);
  return d.toISOString().slice(0, 10);
}

/* ---------------- 筛选 ---------------- */
function passes(p) {
  if (S.clusters.size && !S.clusters.has(p.c)) return false;
  if (S.quartiles.size && !S.quartiles.has(p.q)) return false;
  if (S.oaOnly && !p.oa) return false;
  if (S.sumOnly && !SUM[p.doi]) return false;
  if (S.journal !== "all" && p.j !== S.journal) return false;
  if (S.windowMonths > 0 && p.d < monthsAgo(S.windowMonths)) return false;
  if (S.q) {
    const q = S.q.toLowerCase();
    const hay = (p.t + " " + p.ab + " " + p.au.join(" ") + " " + p.j + " " + p.tp.join(" ")).toLowerCase();
    if (!hay.includes(q)) return false;
  }
  return true;
}

function current() {
  return P.filter(passes);
}

/* ---------------- 顶部读数 ---------------- */
function renderStamp() {
  $("stamp").innerHTML = [
    `数据截止 <b>${esc(M.last)}</b>`,
    `覆盖区间 ${esc(M.first)} — ${esc(M.last)}`,
    `更新于 ${esc(M.generated_at)}`,
  ]
    .map((x) => `<span>${x}</span>`)
    .join("");
}

function renderReadouts(list) {
  const q12 = list.filter((p) => p.q === "Q1" || p.q === "Q2").length;
  const oa = list.filter((p) => p.oa).length;
  const jn = new Set(list.map((p) => p.j)).size;
  const latestMonth = list.length ? list[0].d.slice(0, 7) : "";
  const thisMonth = list.filter((p) => p.d.slice(0, 7) === latestMonth).length;

  const cells = [
    { k: "本月新增", v: thisMonth, i: "篇" },
    { k: "Q1 + Q2", v: q12, i: "篇" },
    { k: "开放获取", v: oa, i: "篇" },
    { k: "覆盖期刊", v: jn, i: "本" },
  ];
  $("readouts").innerHTML = cells
    .map(
      (c) => `<div class="readout">
        <div class="k">${c.k}</div>
        <div class="v">${c.v.toLocaleString()}<i>${c.i}</i></div>
      </div>`
    )
    .join("");
}

/* ---------------- 筛选台 ---------------- */
function chip(label, active, handler, count) {
  const b = document.createElement("button");
  b.className = "chip";
  b.setAttribute("aria-pressed", active ? "true" : "false");
  b.innerHTML = esc(label) + (count != null ? `<span class="n">${count}</span>` : "");
  b.onclick = handler;
  return b;
}

function renderFilters() {
  /* 聚类 */
  const rc = $("row-cluster");
  rc.innerHTML = "";
  const lab = document.createElement("span");
  lab.className = "f-label";
  lab.textContent = "聚类";
  rc.appendChild(lab);

  const allCount = P.length;
  rc.appendChild(
    chip("全部", S.clusters.size === 0, () => {
      S.clusters.clear();
      commit();
    }, allCount)
  );
  CL_ORDER.forEach((c) => {
    const n = P.filter((p) => p.c === c).length;
    if (!n) return;
    rc.appendChild(
      chip(LB[c] || c, S.clusters.has(c), () => {
        S.clusters.has(c) ? S.clusters.delete(c) : S.clusters.add(c);
        commit();
      }, n)
    );
  });

  /* 分区 */
  const rq = $("row-quartile");
  rq.innerHTML = "";
  const lab2 = document.createElement("span");
  lab2.className = "f-label";
  lab2.textContent = "档位";
  rq.appendChild(lab2);
  ["Q1", "Q2", "Q3", "Q4"].forEach((q) => {
    const n = P.filter((p) => p.q === q).length;
    if (!n) return;
    rq.appendChild(
      chip(q, S.quartiles.has(q), () => {
        S.quartiles.has(q) ? S.quartiles.delete(q) : S.quartiles.add(q);
        commit();
      }, n)
    );
  });

  /* 工具行 */
  const rt = $("row-tools");
  rt.innerHTML = "";

  const search = document.createElement("div");
  search.className = "f-search";
  search.innerHTML = `<input id="q" type="search" placeholder="搜索标题、作者、摘要、期刊…" value="${esc(S.q)}">`;
  rt.appendChild(search);
  const input = search.querySelector("input");
  let deb;
  input.addEventListener("input", (e) => {
    clearTimeout(deb);
    const v = e.target.value;
    deb = setTimeout(() => {
      S.q = v.trim();
      S.shown = 120;
      commit(false);
    }, 160);
  });

  /* 期刊下拉：只列出现在数据里的刊 */
  const sel = document.createElement("select");
  sel.id = "jour";
  const names = [...new Set(P.map((p) => p.j))].sort((a, b) => a.localeCompare(b));
  sel.innerHTML =
    `<option value="all">全部期刊（${names.length}）</option>` +
    names.map((n) => `<option value="${esc(n)}"${S.journal === n ? " selected" : ""}>${esc(n)}</option>`).join("");
  sel.onchange = () => {
    S.journal = sel.value;
    S.shown = 120;
    commit(false);
  };
  rt.appendChild(sel);

  /* 时间窗 */
  [[1, "近 1 月"], [3, "近 3 月"], [6, "近 6 月"], [0, "全部"]].forEach(([n, lab3]) => {
    rt.appendChild(
      chip(lab3, S.windowMonths === n, () => {
        S.windowMonths = n;
        S.shown = 120;
        commit();
      })
    );
  });

  /* 仅 OA */
  rt.appendChild(
    chip("仅开放获取", S.oaOnly, () => {
      S.oaOnly = !S.oaOnly;
      commit();
    })
  );

  /* 仅看已做过 8 部分精读的论文：点了就能读到成品，不用再判断值不值得展开 */
  rt.appendChild(
    chip(`仅看精读（${Object.keys(SUM).length}）`, S.sumOnly, () => {
      S.sumOnly = !S.sumOnly;
      S.shown = 120;
      commit();
    })
  );

  $("reset").onclick = () => {
    S.clusters.clear();
    S.quartiles.clear();
    S.q = "";
    S.journal = "all";
    S.windowMonths = 0;
    S.oaOnly = false;
    S.sumOnly = false;
    S.shown = 120;
    commit();
  };
}

/* ---------------- 文献流 ---------------- */
function cardHTML(p, idx) {
  const q = p.q || "";
  const authors =
    p.au.slice(0, 3).map(esc).join("，") + (p.an > 3 ? ` 等 ${p.an} 人` : "");
  const hasSum = !!SUM[p.doi];
  const absText = p.ab ? esc(p.ab) : `<span style="color:var(--muted)">该库未提供摘要</span>`;
  const longAbs = p.abn > 520;

  return `<article class="card" style="border-left-color:${CL_COLOR[p.c] || "#4A4A44"}">
    <div class="rail">
      <span class="q ${q === "Q1" ? "q1" : ""}">${esc(q)}</span>
      <span class="date">${esc(p.d)}</span>
      <span class="cites">被引 ${p.cv}</span>
    </div>
    <div class="body">
      <h2>${esc(p.t)}</h2>
      <div class="meta">
        <span class="jr">${esc(p.j)}</span>
        <span>${authors}</span>
        <span>${esc(LB[p.c] || p.c)}</span>
        ${p.oa ? '<span class="tag-oa">OA</span>' : ""}
        ${p.rc ? `<span>参考文献 ${p.rc} 条</span>` : ""}
      </div>
      <p class="abs clamped" data-ab="${idx}">${absText}</p>
      <div class="acts">
        ${
          hasSum
            ? `<button class="act primary" data-sum="${esc(p.doi)}">8 部分精读</button>`
            : p.oau
            ? `<a class="act" href="${esc(p.oau)}" target="_blank" rel="noopener">开放获取全文</a>`
            : `<button class="act" data-nosum="${esc(p.doi)}">摘要与获取途径</button>`
        }
        <a class="act" href="https://doi.org/${esc(p.doi)}" target="_blank" rel="noopener">DOI 原文</a>
        <button class="act" data-lib="https://doi.org/${esc(p.doi)}">南大图书馆下载</button>
        ${longAbs ? `<button class="act" data-more="${idx}">展开摘要</button>` : ""}
      </div>
    </div>
  </article>`;
}

function renderStream(list) {
  const el = $("stream");
  if (!list.length) {
    el.innerHTML =
      '<div class="empty"><b>没有符合条件的论文</b>调整聚类、档位或时间窗试试，或点“清空筛选”。</div>';
    return;
  }

  const slice = list.slice(0, S.shown);
  const groups = {};
  slice.forEach((p) => {
    const m = p.d.slice(0, 7);
    (groups[m] = groups[m] || []).push(p);
  });

  let html = "";
  Object.keys(groups)
    .sort()
    .reverse()
    .forEach((m) => {
      const { num, label } = fmtMonth(m);
      const g = groups[m];
      const q12 = g.filter((p) => p.q === "Q1" || p.q === "Q2").length;
      html += `<div class="month-head">
        <span class="m-num">${num}</span>
        <span class="m-meta">${label} · ${g.length} 篇 · 其中 Q1/Q2 ${q12} 篇</span>
      </div>`;
      html += g.map((p) => cardHTML(p, P.indexOf(p))).join("");
    });

  if (list.length > S.shown) {
    html += `<div style="padding:26px 0;text-align:center">
      <button class="act" id="more" style="font-size:12px;padding:8px 16px">
        还有 ${list.length - S.shown} 篇 · 继续显示
      </button>
    </div>`;
  }

  el.innerHTML = html;

  /* 挂载交互 —— 每个可点元素都必须有真实行为 */
  el.querySelectorAll("[data-more]").forEach((b) => {
    b.onclick = () => {
      const p = el.querySelector(`.abs[data-ab="${b.dataset.more}"]`);
      p.classList.toggle("clamped");
      b.textContent = p.classList.contains("clamped") ? "展开摘要" : "收起摘要";
    };
  });

  el.querySelectorAll("[data-lib]").forEach((b) => {
    b.onclick = () => {
      toast(
        "即将打开出版社页面。<b>请先经南大 CARSI 统一认证登录</b>：校内直接可下；校外访问时选 “Institutional login / 机构登录”，用统一身份认证账号登录后即可下载 PDF。"
      );
      window.open(b.dataset.lib, "_blank", "noopener");
    };
  });

  el.querySelectorAll("[data-nosum]").forEach((b) => {
    b.onclick = () => openNoFullText(b.dataset.nosum);
  });

  el.querySelectorAll("[data-sum]").forEach((b) => {
    b.onclick = () => openDrawer(b.dataset.sum);
  });

  const more = $("more");
  if (more) {
    more.onclick = () => {
      S.shown += 120;
      renderStream(current());
    };
  }
}

/* ---------------- 精读抽屉 ---------------- */
const SEC_NAMES = [];

/* 抽屉只有一个开关处，避免三处重复写 open 逻辑 */
function showDrawer() {
  $("drawer").classList.add("open");
  $("drawer").setAttribute("aria-hidden", "false");
  $("scrim").classList.add("on");
  $("dw-body").scrollTop = 0;
  document.body.style.overflow = "hidden";
}

/* 没有精读的论文：不弹转瞬即逝的提示，直接开抽屉给完整摘要 + 三条取文途径 */
function openNoFullText(doi) {
  const p = P.find((x) => x.doi === doi) || {};
  $("dw-kicker").textContent = "尚未精读 · 摘要与原文";
  $("dw-title").textContent = p.t || "";
  $("dw-sub").textContent = [p.j, p.d, doi].filter(Boolean).join("　·　");
  const abs = p.ab
    ? esc(p.ab)
    : '<span style="color:var(--muted)">该库未提供摘要</span>';
  $("dw-body").innerHTML = `
    <div class="dw-abs">${abs}</div>
    <div class="dw-links">
      ${p.oau ? `<a class="act" href="${esc(p.oau)}" target="_blank" rel="noopener">开放获取全文</a>` : ""}
      <a class="act" href="https://doi.org/${esc(doi)}" target="_blank" rel="noopener">DOI 原文页</a>
      <a class="act" href="https://doi.org/${esc(doi)}" target="_blank" rel="noopener">南大图书馆（走 CARSI）</a>
    </div>
    <div class="drawer-empty" style="padding-top:22px">
      这篇还没做 8 部分精读。精读的第 3、5、7、8 部分只能从全文里读出来，摘要里没有，所以每月只挑 30 篇做完整精读，其余都是摘要 + 原文直链。<br><br>
      站内现有 <b>${Object.keys(SUM).length}</b> 篇完整精读，点带绿色边框的「8 部分精读」即可。
    </div>`;
  showDrawer();
}

function openDrawer(doi) {
  const s = SUM[doi];
  if (!s) return;
  const p = P.find((x) => x.doi === doi) || {};

  $("dw-kicker").textContent = `${s.depth || "精读"} · 生成于 ${s.read_at || ""}`;
  $("dw-title").textContent = p.t || "";
  $("dw-sub").textContent = [p.j, p.d, doi].filter(Boolean).join("　·　");

  $("dw-body").innerHTML = s.sections
    .map((sec) => {
      if (sec.list) {
        return `<div class="sec">
          <div class="idx">${esc(sec.no)}</div>
          <div>
            <h3>${esc(sec.title)}</h3>
            <ul class="refs">${sec.list.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
          </div>
        </div>`;
      }
      const paras = String(sec.text || "")
        .split(/\n\n+/)
        .map((t) => `<p>${esc(t)}</p>`)
        .join("");
      return `<div class="sec">
        <div class="idx">${esc(sec.no)}</div>
        <div><h3>${esc(sec.title)}</h3>${paras}</div>
      </div>`;
    })
    .join("");

  showDrawer();
}

function closeDrawer() {
  $("drawer").classList.remove("open");
  $("drawer").setAttribute("aria-hidden", "true");
  $("scrim").classList.remove("on");
  document.body.style.overflow = "";
}

/* ---------------- 趋势图 ---------------- */
let chart = null;
function renderChart() {
  const t = DATA.trend;
  const el = $("chart");
  if (!t.months.length || typeof echarts === "undefined") {
    el.style.display = "none";
    return;
  }
  chart = echarts.init(el, null, { renderer: "canvas" });
  const opt = {
    animation: false,
    grid: { left: 30, right: 8, top: 26, bottom: 22 },
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "shadow" },
      backgroundColor: "#14161A",
      borderWidth: 0,
      textStyle: { color: "#F2F1EC", fontSize: 11, fontFamily: "monospace" },
    },
    legend: {
      top: 0,
      left: 0,
      itemWidth: 8,
      itemHeight: 8,
      itemGap: 12,
      textStyle: { fontSize: 10, color: "#6E6A60", fontFamily: "monospace" },
      data: t.series.map((s) => s.name),
    },
    xAxis: {
      type: "category",
      data: t.months.map((m) => m.slice(2).replace("-", ".")),
      axisLine: { lineStyle: { color: "#CFCCC1" } },
      axisTick: { show: false },
      axisLabel: { fontSize: 10, color: "#6E6A60", fontFamily: "monospace" },
    },
    yAxis: {
      type: "value",
      splitLine: { lineStyle: { color: "#E2E0D8" } },
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { fontSize: 10, color: "#6E6A60", fontFamily: "monospace" },
    },
    series: t.series.map((s) => ({
      name: s.name,
      type: "bar",
      stack: "m",
      data: s.data,
      barMaxWidth: 46,
      itemStyle: { color: CL_COLOR[s.key], borderWidth: 0 },
      emphasis: { itemStyle: { opacity: 0.82 } },
    })),
  };
  chart.setOption(opt);
  window.addEventListener("resize", () => chart && chart.resize());
}

/* ---------------- 主渲染 ---------------- */
function commit(withFilters = true) {
  if (withFilters) renderFilters();
  const list = current();
  $("count").innerHTML = `命中 <b>${list.length}</b> 篇 · 全库 ${P.length} 篇`;
  renderStream(list);
  renderReadouts(list);
}

function boot() {
  renderStamp();
  renderFilters();
  renderChart();
  commit(false);

  $("close-x").onclick = closeDrawer;
  $("scrim").onclick = closeDrawer;
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeDrawer();
  });

  $("trend-head").onclick = () => {
    const box = $("trend");
    box.classList.toggle("collapsed");
    if (!box.classList.contains("collapsed") && chart) chart.resize();
  };

  /* 只有一个精读时，直接给个入口提示 */
  const first = Object.keys(SUM)[0];
  if (first) {
    setTimeout(() => {
      toast(
        `站内已有 <b>${Object.keys(SUM).length} 篇</b>全文精读，点带绿色边框的「8 部分精读」查看。示例：${esc(
          (P.find((p) => p.doi === first) || {}).j || ""
        )}`,
        5200
      );
    }, 1400);
  }
}

boot();
