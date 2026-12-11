/* 스윔레인 (L1) — 행 = 담당 트랙·사람(lanes), 열 = 단계(stages, 없으면 vocab.stages).
 * 같은 줄의 카드는 순서대로 화살표로 잇는다(side:true 인 카드는 뺀다). */
PK.B.swimlane = (d, b) => {
  const e = PK.esc, id = "sw-" + b._id;
  const stages = b.stages || (PK.V && PK.V.stages) || [];
  const n = stages.length;
  let h = `<div class="swim-h first">${e(b.corner || "담당 · 단계")}</div>` + stages.map((s, i) => `<div class="swim-h">${e(s)}<span class="num">${i + 1}</span></div>`).join("");
  (b.lanes || []).forEach((l, li) => {
    if (li) h += `<div class="lane-sep"></div>`;
    h += `<div class="lane-label"><span class="box actor">${e(l.name)}</span>${l.who ? `<small>${e(l.who)}</small>` : ""}${l.link ? `<a class="glink" href="${e(l.link)}" target="_blank" rel="noopener"${PK.tip(["이 줄의 바로가기"])}>${e(PK.linkLabel(l.link))} ↗</a>` : ""}</div>`;
    for (let i = 0; i < n; i++) h += `<div class="cell">${(l.cards || []).map((c, ci) => c.stage === i ? PK.card(c, "", l).replace(/^<(a|span)/, `<$1 data-lane="${li}" data-i="${ci}"${c.side ? ` data-side="1"` : ""}`) : "").join("")}</div>`;
  });
  if (b.arrows !== false) PK.after.push(() => PK.drawArrows(id));
  const used = [...new Set((b.lanes || []).flatMap(l => (l.cards || []).map(c => c.state)).filter(Boolean))];
  const legend = b.legend === false ? "" : PK.legend(b.legend || used, b.legend_note || "칸에 커서를 올리면 담당과 출처가 보이고, 누르면 출처가 열립니다(있는 경우).");
  return `<div class="scroll"><div class="swim" id="${id}"><svg class="arrows"><defs><marker id="ah-${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#1a1a1a"/></marker></defs></svg><div class="swim-grid" style="grid-template-columns:170px repeat(${n},minmax(150px,1fr))">${h}</div></div></div>${legend}`;
};

PK.drawArrows = id => {
  const root = PK.$(id); if (!root) return;
  const svg = root.querySelector("svg.arrows"), base = root.getBoundingClientRect();
  svg.querySelectorAll("path.a").forEach(p => p.remove());
  const byLane = {};
  root.querySelectorAll("[data-lane]:not([data-side])").forEach(el => (byLane[el.dataset.lane] ||= []).push(el));
  Object.values(byLane).forEach(els => {
    els.sort((a, b) => a.dataset.i - b.dataset.i);
    for (let i = 0; i < els.length - 1; i++) {
      const a = els[i].getBoundingClientRect(), b = els[i + 1].getBoundingClientRect();
      const stacked = Math.abs(a.left - b.left) < a.width / 2 && b.top > a.bottom - 2;
      let dstr;
      if (stacked) { const x = a.left + a.width / 2 - base.left; dstr = `M${x},${a.bottom - base.top} L${x},${b.top - base.top - 1}`; }
      else {
        const x1 = a.right - base.left, y1 = a.top + a.height / 2 - base.top, x2 = b.left - base.left - 1, y2 = b.top + b.height / 2 - base.top;
        const mx = (x1 + x2) / 2;
        dstr = Math.abs(y1 - y2) < 3 ? `M${x1},${y1} L${x2},${y2}` : `M${x1},${y1} L${mx},${y1} L${mx},${y2} L${x2},${y2}`;
      }
      const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
      p.setAttribute("class", "a"); p.setAttribute("d", dstr); p.setAttribute("fill", "none"); p.setAttribute("stroke", "#1a1a1a"); p.setAttribute("stroke-width", "1.5"); p.setAttribute("marker-end", `url(#ah-${id})`);
      svg.appendChild(p);
    }
  });
};
