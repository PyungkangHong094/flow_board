/* 일반 블록 — table, cards, compare, list, timeline, gates, note, columns */
(() => {
  const e = PK.esc;

  /* 표. columns[].look: state(상태 상자) / yn(있음·없음 칠) / id(번호 상자) / src(출처 꼬리표) / muted / bold */
  const cell = (c, v, row) => {
    if (c.look === "state") return `<span class="box ${PK.look(v)}">${e(PK.stateLabel(v))}</span>`;
    if (c.look === "id") return `<span class="box doc ${row.urgent ? "lk-gate" : ""}">${e(v)}</span>`;
    if (c.look === "src") return PK.srcTags(v);
    if (c.look === "bold") return `<b>${e(v)}</b>`;
    return e(Array.isArray(v) ? v.join(", ") : v);
  };
  const ynCls = v => /^(있음|예|yes|y|o|done)/i.test(v) ? "y" : /^(없음|아니오|no|n|x)/i.test(v) ? "n" : v ? "p" : "";
  PK.table = (cols, rows) => `<div class="scroll"><table class="t"><thead><tr>${cols.map(c => `<th>${e(c.label)}</th>`).join("")}</tr></thead><tbody>${rows.map(r =>
    `<tr${r.note ? PK.tip([r.note]) : ""}>${cols.map(c => `<td class="${c.look === "yn" ? ynCls(String(r[c.key] ?? "")) : c.look === "muted" ? "muted" : ""}">${cell(c, r[c.key] ?? "", r)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  PK.B.table = (d, b) => b.fold ? PK.fold(b._id, `${e(b.fold_title || "펼쳐 보기")}<span class="num">${(b.rows || []).length}</span>`, PK.table(b.columns, b.rows || [])) : PK.table(b.columns, b.rows || []);

  /* 카드 묶음 */
  PK.B.cards = (d, b) => `<div class="grid">${(b.items || []).map(x => `<div class="card ${x.state ? PK.look(x.state) : ""} ${x.confidence === "추정" ? "guess" : ""}"><h3>${e(x.title)}${x.tag ? `<span class="kind">${e(x.tag)}</span>` : ""}</h3>${x.text ? `<p>${e(x.text)}</p>` : ""}${x.src ? `<div class="src">${PK.srcTags(x.src)}</div>` : ""}</div>`).join("")}</div>`;

  /* 나란히 맞춰 보기: 첫 칸(머리) + 여러 칸 */
  PK.B.compare = (d, b) => {
    const n = (b.columns || []).length, tmpl = `170px repeat(${n - 1},1fr)`;
    return `<div class="stage-head" style="grid-template-columns:${tmpl};display:grid">${b.columns.map(c => `<div>${e(c)}</div>`).join("")}</div>` +
      (b.rows || []).map(r => `<div class="rows3" style="grid-template-columns:${tmpl}"><div class="c0">${e(r.head)}${r.sub ? `<small>${e(r.sub)}</small>` : ""}</div>${r.cells.map((c, i) => `<div class="${r.tones && r.tones[i] ? "tone-" + e(r.tones[i]) : ""}">${b.columns[i + 1] ? `<div class="k">${e(b.columns[i + 1])}</div>` : ""}${e(c)}</div>`).join("")}</div>`).join("");
  };

  /* 목록 */
  PK.B.list = (d, b) => (b.items || []).map((x, i) => {
    const o = typeof x === "string" ? { text: x } : x;
    return `<div class="li">${b.ordered ? `${i + 1}. ` : ""}${e(o.text)}${o.sub || o.src ? `<small>${e(o.sub || "")} ${o.src ? PK.srcTags(o.src) : ""}</small>` : ""}</div>`;
  }).join("");

  /* 시간 줄 */
  PK.B.timeline = (d, b) => `<div class="tl">${(b.items || []).map(x => `<div class="tl-row"><span class="tl-date">${e(x.date)}</span><span class="tl-dot ${PK.look(x.state)}"></span><div><b>${e(x.title)}</b>${x.state ? ` <span class="box ${PK.look(x.state)}" style="font-size:10.5px;padding:0 5px">${e(PK.stateLabel(x.state))}</span>` : ""}${x.text ? `<div class="muted">${e(x.text)}</div>` : ""}${x.src ? `<div>${PK.srcTags(x.src)}</div>` : ""}</div></div>`).join("")}</div>`;

  /* 관문: 정해야 할 것과 정해진 것. open/decided 를 주지 않으면 registry 를 쓴다. open 에 번호 목록만 줘도 된다 */
  PK.B.gates = (d, b) => {
    const reg = d.registry || {};
    const qs = (b.open || reg.questions || []).map(q => typeof q === "string" ? (reg.questions || []).find(x => x.id === q) || { id: q, title: "(목록에 없음)" } : q);
    const ds = b.decided || reg.decisions || [];
    const open = `<div class="detail wide"><h3>${e(b.open_title || "정해야 할 것")}<span class="num">${qs.length}</span></h3>${PK.table([{ key: "id", label: "번호", look: "id" }, { key: "title", label: "무엇을", look: "bold" }, { key: "draft", label: "지금 초안·상황" }, { key: "src", label: "출처", look: "src" }], qs)}</div>`;
    const done = ds.length ? `<div class="detail wide"><h3>${e(b.decided_title || "정해진 것")}<span class="num">${ds.length}</span></h3>${PK.table([{ key: "id", label: "번호" }, { key: "title", label: "결정", look: "bold" }, { key: "state", label: "상태" }, { key: "date", label: "날짜", look: "muted" }, { key: "src", label: "출처", look: "src" }], ds)}</div>` : "";
    return `<div class="cols">${open}${done}</div>`;
  };

  /* 쪽지 */
  PK.B.note = (d, b) => `<div class="card ${b.tone ? "tone-" + e(b.tone) : ""}" style="border-style:dashed">${e(b.text)}</div>`;

  /* 칸 나누기: 안의 블록을 나란히 (판 머리 없이 작은 제목) */
  PK.B.columns = (d, b) => `<div class="cols">${(b.blocks || []).map((x, i) => {
    const inner = { ...x, _id: x.id || `${b._id}-${i + 1}` };
    const body = (PK.B[x.type] || (() => `<div class="err">모르는 블록 ${e(x.type)}</div>`))(d, inner);
    return `<div class="detail ${x.wide ? "wide" : ""}" id="${e(inner._id)}">${x.title ? `<h3>${e(x.title)}</h3>` : ""}${x.lead ? `<p class="muted">${e(x.lead)}</p>` : ""}${body}</div>`;
  }).join("")}</div>`;
})();
