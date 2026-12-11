/* 흐름 단계 (L2) — 위에 단계 띠(칩), 아래에 단계마다 한 줄 표.
 * items: [{n, name, state, cells:{열키: 글}, gates:[관문 번호], next, src}]
 * columns: [{key, label}] — 표의 가운데 열. gates 가 있는 단계는 붉은 띠(관문)가 붙는다. */
PK.B.stages = (d, b) => {
  const e = PK.esc, items = b.items || [], cols = b.columns || [], bid = b._id;
  const qmap = Object.fromEntries(((d.registry || {}).questions || []).map(q => [q.id, q.title]));
  const anchor = (s, i) => `${bid}-s${s.n ?? i + 1}`;
  const strip = `<div class="strip">${items.map((s, i) => `${i ? '<div class="arrow">→</div>' : ""}<a class="box chip ${PK.look(s.state)} ${(s.gates || []).length ? "has-gate" : ""}" href="#${anchor(s, i)}"${PK.tip([PK.stateLabel(s.state), (s.gates || []).length ? "걸린 결정: " + s.gates.join(", ") : ""])}><b>${e(s.n ?? i + 1)}</b>${e(s.name)}<small>${e(PK.stateLabel(s.state))}</small></a>`).join("")}</div>`;
  const used = [...new Set(items.map(s => s.state))];
  const counts = used.map(k => `${e(PK.stateLabel(k))} <b class="${PK.look(k) === "lk-missing" ? "g" : ""}">${items.filter(s => s.state === k).length}</b>`).join(" · ");
  const count = `<p class="count">${items.length}단계 중 ${counts}.${b.count_note ? " " + e(b.count_note) : ""}</p>`;
  const head = cols.length ? `<div class="stage-head" style="--cols:${cols.length}"><div>단계</div>${cols.map(c => `<div>${e(c.label)}</div>`).join("")}<div>걸린 결정 · 다음</div></div>` : "";
  const rows = items.map((s, i) => `<div class="stage ${(s.gates || []).length ? "has-gate" : ""}" id="${anchor(s, i)}" style="--cols:${cols.length}">
      <div class="s-name ${PK.look(s.state)}"><b>${e(s.n ?? i + 1)}단계</b>${e(s.name)}<br><span class="box ${PK.look(s.state)}">${e(PK.stateLabel(s.state))}</span>${s.src ? `<div>${PK.srcTags(s.src)}</div>` : ""}</div>
      ${cols.map(c => `<div><div class="k">${e(c.label)}</div>${e((s.cells || {})[c.key] || "")}</div>`).join("")}
      <div>${(s.gates || []).map(id => `<span class="q"><b>${e(id)}</b> ${e(qmap[id] || "")}</span>`).join("") || '<span class="q muted">걸린 결정 없음</span>'}${s.next ? `<div>→ ${e(s.next)}</div>` : ""}</div>
    </div>`).join("");
  return strip + PK.legend(b.legend || used) + count + (b.table === false ? "" : `<div style="margin-top:22px">${head}${rows}</div>`);
};
