/* 그림 (Mermaid) — flow / sequence / state / erd 블록과, 여러 장을 꼬리표로 묶는 diagrams 블록.
 * 색은 엔진(mermaid_theme.py)이 역할 이름에 따라 붙이고, 여기서는 테마 변수로 초기화만 한다. */
PK.mermaidReady = false;
PK.initMermaid = () => {
  if (!window.mermaid || PK.mermaidReady) return !!window.mermaid;
  mermaid.initialize({
    startOnLoad: false, securityLevel: "strict", theme: "base",
    themeVariables: window.PK_MERMAID_THEME || {},
    fontFamily: (window.PK_MERMAID_THEME || {}).fontFamily,
    flowchart: { htmlLabels: true, curve: "basis", padding: 12 },
    sequence: { mirrorActors: false, wrap: true, width: 160 },
    er: { fontSize: 12 },
  });
  return (PK.mermaidReady = true);
};
PK.diagramQueue = [];
PK.diaBox = (x, kindTag) => {
  const e = PK.esc, id = "d-" + x.id;
  PK.diagramQueue.push(x);
  const head = x.title || x.tag ? `<h3>${e(x.title || "")}${x.tag ? `<span class="kind ${/초안|추정|draft/i.test(x.tag) ? "draft" : ""}">${e(x.tag)}</span>` : ""}</h3>` : "";
  return `<div class="dia" id="${e(id)}">${head}${x.note ? `<p>${e(x.note)}</p>` : ""}<div class="canvas ${x.wide ? "wide" : ""}" id="c-${e(x.id)}" data-kind="${e(kindTag || "")}"></div></div>`;
};
PK.drawDiagrams = async () => {
  const list = PK.diagramQueue.splice(0);
  if (!PK.initMermaid()) { list.forEach(x => { const el = PK.$("c-" + x.id); if (el) el.innerHTML = `<div class="err">그림 도구(Mermaid)를 불러오지 못했습니다. 원문:\n${PK.esc(x.src)}</div>`; }); return; }
  // 글꼴이 다 온 뒤에 그려야 글 폭을 바르게 잰다(먼저 그리면 상자 안 글이 잘린다)
  if (document.fonts) { try { await document.fonts.load('600 14px "Pretendard Variable"', "가나다ABC"); await document.fonts.ready; } catch (e) {} }
  for (const x of list) {
    const el = PK.$("c-" + x.id); if (!el) continue;
    try { el.innerHTML = (await mermaid.render("m-" + x.id + "-" + Date.now(), x.src)).svg; }
    catch (err) { el.innerHTML = `<div class="err">그림을 그리지 못했습니다: ${PK.esc(err.message || err)}</div>`; }
  }
  PK.diagramsDone = true;
};
const single = kind => (d, b) => { PK.after.push(PK.drawDiagrams); return PK.diaBox({ ...b, id: b._id, title: b.subtitle || "" , plate: undefined }, kind); };
["flow", "sequence", "state", "erd"].forEach(k => PK.B[k] = single(k));
PK.B.diagrams = (d, b) => {
  PK.after.push(PK.drawDiagrams);
  const items = b.items || [];
  return `<div class="tabs">${items.map(x => `<a href="#d-${PK.esc(x.id)}">${PK.esc(x.title)}</a>`).join("")}</div>` + items.map(x => PK.diaBox(x)).join("");
};
