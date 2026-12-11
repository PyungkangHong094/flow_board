/* 층 지도 (L0) — 한 층(floor) = 가운데 큰 판 + 양옆 사람(left/right) + 위·아래 덩어리(top/bottom 패널).
 * 가운데 판 안에는 단계 띠(steps), 두 갈래 칸(columns + hand), 꼬리표 묶음(chips)을 넣을 수 있다.
 * 층 사이 연결 쪽지(links)는 그 층 위에 그린다. 층은 여러 개 쌓을 수 있다. */
PK.B["layer-map"] = (d, b) => {
  const e = PK.esc;
  const panel = p => {
    const rows = (p.rows || []).map(r => {
      const show = r.cards || [];   // 층 지도에는 설계자가 고른 카드(보통 지금·관문 1~3개)만 넣는다
      return `<div class="ov-line"><span class="box actor">${e(r.actor)}${r.who ? `<small>${e(r.who)}</small>` : ""}</span>${show.length ? `<span class="arrow">→</span>` : ""}${show.map(c => PK.card(c, "", { who: r.who })).join("")}</div>`;
    }).join("");
    const docs = p.docs || [];
    return `<div class="ov-panel"><h3>${e(p.label)}${p.range ? `<span class="num">${e(p.range)}</span>` : ""}</h3>${rows}${docs.length ? `<div class="ov-line">${docs.map(x => `<span class="box doc">${e(x)}</span>`).join("")}</div>` : ""}</div>`;
  };
  const side = s => !s ? "<div></div>" : `<div class="ov-side">${s.out ? `<div class="flow">${e(s.out)} →</div>` : ""}<span class="box actor">${e(s.name)}${s.sub ? `<small>${e(s.sub)}</small>` : ""}</span>${s.in ? `<div class="flow">← ${e(s.in)}</div>` : ""}</div>`;
  const steps = st => {
    const items = st.items || [];
    return `<div class="ov-life"><div class="lbl">${e(st.label || "흐름 · 어디까지 만들어졌나")}</div><div class="ov-steps" style="grid-template-columns:repeat(${items.length},1fr)">${items.map((s, i) =>
      `<span class="box ${PK.look(s.state)} ${s.gate ? "has-gate" : ""}"${PK.tip([s.state ? "상태: " + PK.stateLabel(s.state) : "", s.gate ? "걸린 결정 있음" : ""])}><small>${i + 1}</small><b>${e(s.title)}</b><small>${e(s.sub || "–")}</small></span>`).join("")}</div>${st.axis !== "" ? `<div class="ov-axis">${e(st.axis || "순서 →")}</div>` : ""}</div>`;
  };
  const floor = f => {
    const top = f.top || [], bottom = f.bottom || [], cols = Math.max(top.length, bottom.length, 1);
    const blocks = list => list.length && f.core !== false ? `<div class="ov-blocks" style="grid-template-columns:repeat(${list.length},1fr)">${list.map(p => `<span class="box now lk-dark">${e(p.label)}</span>`).join("")}</div>` : "";
    const columns = (f.columns || []).length ? `<div class="ov-two" style="grid-template-columns:${f.columns.map(() => "1fr").join(" auto ")}">${f.columns.map(c => `<div class="ov-lay tone-${e(c.tone || "plain")}"><b>${e(c.label)}</b>${c.items.map(x => `<span class="box">${e(x)}</span>`).join("")}</div>`).join(`<div class="ov-hand">${e(f.hand || "→")}</div>`)}</div>` : "";
    const chips = f.chips ? `<div class="ov-life"><div class="lbl">${e(f.chips.label || "")}</div><div class="ov-asks">${(f.chips.items || []).map(x => `<span class="box">${e(x)}</span>`).join("")}</div></div>` : "";
    const links = f.links ? `<div class="ov-link"><div class="lbl">${e(f.links.label || "층 사이 연결")}</div>${(f.links.items || []).map(k => `<div class="lk"><b>${e(k.from)} → ${e(k.to)}</b>${e(k.text)}</div>`).join("")}</div>` : "";
    const note = f.note || f.src ? `<div class="ov-note">${f.note ? e(f.note) : ""}${f.src ? " · 근거 " + PK.srcTags(f.src) : ""}</div>` : "";
    const pad = `style="grid-template-columns:repeat(${cols},1fr)"`;
    return `${links}${f.heading ? `<h3 class="ov-layer">${e(f.heading)}</h3>` : ""}
      ${top.length ? `<div class="ov-row ov-top" ${pad}>${top.map(panel).join("")}</div>` : ""}
      <div class="ov-mid">${side(f.left)}
        <div class="ov-center ${f.tone ? "tone-" + e(f.tone) : ""}"><h3>${e(f.title)}</h3>
          ${blocks(top)}${f.steps ? steps(f.steps) : ""}${columns}${chips}${blocks(bottom)}${note}
        </div>${side(f.right)}</div>
      ${bottom.length ? `<div class="ov-row ov-bottom" ${pad}>${bottom.map(panel).join("")}</div>` : ""}`;
  };
  return `${b.scope ? `<p class="scope"><b>${e(b.scope_label || "범위")}</b>${e(b.scope)}</p>` : ""}<div class="scroll"><div class="ov">${(b.floors || []).map(floor).join(`<div style="height:40px"></div>`)}</div></div>`;
};
