/* 페이지 조립 — 표지, 차례, 묶음 구분선, 번호 판. 데이터는 window.PK_DATA (페이지마다 따로 만든 *.data.js).
 * refresh 초마다 데이터 파일을 다시 읽어 내용이 바뀌었을 때만 다시 그린다. ?pkcheck=1 이면 다 그린 뒤 넘침 검사 결과를 DOM 에 적는다. */
(() => {
  const e = PK.esc;
  let lastKey = "";

  function cover(d, pg) {
    const p = d.project || {};
    const period = p.period ? ` · ${e(p.period.start)} ~ ${e(p.period.end)}` : "";
    let day = "";
    if (p.period) {
      const s = PK.toDate(p.period.start), t = PK.toDate(p.period.end), dayMs = 86400000;
      const total = Math.round((t - s) / dayMs) + 1, n = Math.min(Math.max(Math.floor((Date.now() - s) / dayMs) + 1, 1), total);
      day = ` · <b>${n}일차</b> / ${total}일`;
    }
    const age = d.generated_at ? Math.round((Date.now() - PK.toDate(d.generated_at).getTime()) / 60000) : 0;
    PK.$("eyebrow").innerHTML = `${e(pg.eyebrow || p.eyebrow || p.name)}${p.tagline ? ` · <span>${e(p.tagline)}</span>` : ""}`;
    PK.$("title").textContent = pg.title;
    PK.$("meta").innerHTML = [p.version ? `<b>${/^\d/.test(p.version) ? "v" : ""}${e(p.version)}</b>` : "", period.replace(/^ · /, ""), day.replace(/^ · /, ""), `판 ${pg.blocks.filter(b => b.plate !== false).length}장`].filter(Boolean).join(" · ") + ` <span class="live ${age > 90 ? "stale" : ""}"><i></i>${e(d.generated_at || "")} 생성 (${PK.ago(d.generated_at)})</span>`;
  }

  function toc(pg, plates) {
    const groups = pg.groups && pg.groups.length ? pg.groups : [{ id: "", name: "차례", tone: "c" }];
    const cols = groups.map(g => {
      const mine = plates.filter(p => (p.b.group || "") === g.id || (!pg.groups || !pg.groups.length));
      const links = (pg.links || []).filter(l => (l.group || "") === g.id || (!pg.groups || !pg.groups.length));
      return `<div class="tg t-${e(g.tone || "c")}"><div class="tg-h">${e(g.name)}${g.sub ? `<small>${e(g.sub)}</small>` : ""}</div>${mine.map(p => `<a href="#${e(p.b._id)}"><b>${PK.pad(p.n)}</b>${e(p.b.title || p.b.type)}</a>`).join("")}${links.map(l => `<a href="${e(l.href)}" class="out-link"><b>↗</b>${e(l.text)}</a>`).join("")}</div>`;
    });
    PK.$("toc").style.setProperty("--toc-cols", Math.min(groups.length, 3));
    PK.$("toc").innerHTML = cols.join("");
  }

  async function render(d) {
    const pg = d.page;
    cover(d, pg);
    const key = JSON.stringify({ ...d, generated_at: "" });
    if (key === lastKey) return;
    lastKey = key;
    const y = window.scrollY;
    PK.after = [];
    let n = 0, lastGroup = null;
    const plates = [];
    const html = pg.blocks.map((b, i) => {
      b._id = b.id || "b" + (i + 1);
      const draw = PK.B[b.type];
      const body = draw ? draw(d, b) : `<div class="err">모르는 블록 종류: ${e(b.type)}</div>`;
      if (b.plate === false) return `<div id="${e(b._id)}" style="margin-top:22px">${body}</div>`;
      n += 1; plates.push({ n, b });
      let sep = "";
      const g = (pg.groups || []).find(x => x.id === b.group);
      if (g && b.group !== lastGroup && lastGroup !== null) sep = `<div class="group-sep t-${e(g.tone || "c")}"><span>${e(g.name)}</span>${g.sub ? `<small>${e(g.sub)}</small>` : ""}</div>`;
      if (g) lastGroup = b.group; else if (lastGroup === null) lastGroup = "";
      return sep + PK.plate(n, b.kind || "", b.title || "", b._id, body, b.caption, b.lead);
    }).join("");
    toc(pg, plates);
    PK.$("plates").innerHTML = html;
    window.scrollTo(0, y);
    for (const f of PK.after) { try { await f(); } catch (err) { console.error(err); } }
    PK.rendered = true;
    if (/[?&]pkcheck=1/.test(location.search)) PK.selfCheck();
  }
  PK.render = render;

  const redraw = () => document.querySelectorAll(".swim").forEach(s => PK.drawArrows(s.id));
  window.addEventListener("resize", redraw);
  if (document.fonts) document.fonts.ready.then(redraw);

  /* 넘침 검사: 상자·칸·카드가 제 폭보다 넓은 글을 품었는지, 페이지가 가로로 넘치는지.
   * 가로 스크롤을 일부러 둔 .scroll 안의 판 폭은 넘침으로 치지 않는다(안의 상자는 본다). */
  PK.selfCheck = () => {
    const sel = ".box, .cell, .card, .chip, .stage > div, .rows3 > div, .ov-panel, .lane-label, .detail, .tg, td";
    const bad = [];
    document.querySelectorAll(sel).forEach(el => {
      if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== "auto") {
        const plate = el.closest(".plate, [id]");
        bad.push({ sel: el.className || el.tagName, text: (el.textContent || "").trim().slice(0, 40), over: el.scrollWidth - el.clientWidth, plate: plate ? plate.id : "" });
      }
    });
    const doc = document.scrollingElement;
    const links = [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute("href").slice(1)).filter(h => h && !document.getElementById(decodeURIComponent(h)));
    const errs = [...document.querySelectorAll(".err")].map(x => x.textContent.slice(0, 120));
    const out = document.createElement("script");
    out.type = "application/json"; out.id = "pk-check";
    out.textContent = JSON.stringify({ width: innerWidth, page_overflow: doc.scrollWidth - innerWidth, overflow: bad, broken_anchors: [...new Set(links)], errors: errs, diagrams: document.querySelectorAll(".dia svg").length });
    document.body.appendChild(out);
    document.body.setAttribute("data-pk-height", Math.ceil(doc.scrollHeight));
  };

  function load() {
    const s = document.createElement("script");
    s.src = window.PK_DATA_FILE + "?t=" + Date.now();
    s.onload = () => { s.remove(); if (window.PK_DATA) render(window.PK_DATA); };
    s.onerror = () => { s.remove(); if (!lastKey && window.PK_DATA) render(window.PK_DATA); };
    document.head.appendChild(s);
  }
  // 처음에는 함께 실린 데이터로 바로 그리고, 그 뒤로는 파일을 다시 읽는다(file:// 로 열어도 보이게)
  if (window.PK_DATA) render(window.PK_DATA);
  if (window.PK_REFRESH > 0 && location.protocol !== "file:") setInterval(load, window.PK_REFRESH * 1000);
})();
