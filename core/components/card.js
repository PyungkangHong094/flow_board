/* 카드(상자) — 공통 칸: title, state, who, src, confidence, next, note, date, by, link */
PK.look = s => {
  const V = PK.V || {}, k = (V.state_alias || {})[s] || s;
  const st = (V.states || {})[k];
  return st ? "lk-" + st.look : "";
};
PK.stateLabel = s => { const V = PK.V || {}, k = (V.state_alias || {})[s] || s; return ((V.states || {})[k] || {}).label || s || ""; };

PK.card = (c, extra = "", lane = null) => {
  const e = PK.esc;
  const sub = [c.date, c.note].filter(Boolean).join(" · ");
  const url = PK.srcHref(c.src), href = url || c.link, tag = href ? "a" : "span";
  const srcText = PK.srcText(c.src);
  const t = PK.tip([
    PK.saidBy(c),
    lane && lane.who ? `담당: ${lane.who}` : (c.who ? `담당: ${c.who}` : ""),
    c.state ? `상태: ${PK.stateLabel(c.state)}` : "",
    c.note,
    srcText ? `출처: ${srcText}` : (c.confidence === "추정" ? "" : "출처 없음"),
    c.confidence === "추정" ? "추정 (직접 확인 전)" : "",
    url ? "누르면 출처가 열립니다" : (c.link ? "누르면 바로가기가 열립니다" : ""),
  ]);
  const cls = ["box", PK.look(c.state), c.confidence === "추정" ? "guess" : "", extra].filter(Boolean).join(" ");
  const main = `<${tag}${t} class="${cls}"${href ? ` href="${e(href)}" target="_blank" rel="noopener"` : ""}>${e(c.title)}${sub ? `<small>${e(sub)}</small>` : ""}</${tag}>`;
  return main
    + (url && c.link ? `<a class="glink" href="${e(c.link)}" target="_blank" rel="noopener"${PK.tip(["바로가기"])}>${e(PK.linkLabel(c.link))} ↗</a>` : "")
    + (c.next ? `<a class="glink" href="${e(c.next)}"${PK.tip(["아래 층에서 자세히"])}>자세히 ↘</a>` : "");
};

/* 판(plate) 틀 */
PK.plate = (n, kind, title, id, body, caption, lead) =>
  `<section class="plate" id="${PK.esc(id)}"><div class="plate-head"><span class="pill">${PK.pad(n)}</span>${kind ? `<span class="plate-kind">${PK.esc(kind)}</span>` : ""}<h2>${PK.esc(title)}</h2></div>${lead ? `<p class="lead">${PK.esc(lead)}</p>` : ""}${body}${caption ? `<p class="caption">${PK.esc(caption)}</p>` : ""}</section>`;

/* 접는 칸. 열림 상태는 페이지마다 localStorage 에 남긴다 */
PK.FOLD_KEY = "pk-fold:" + location.pathname;
PK.foldOpen = () => { try { return new Set(JSON.parse(localStorage.getItem(PK.FOLD_KEY) || "[]")); } catch (e) { return new Set(); } };
PK.fold = (id, title, body) => `<details class="fold" data-fold="${PK.esc(id)}"${PK.foldOpen().has(id) ? " open" : ""}><summary><h3>${title}</h3></summary>${body}</details>`;
document.addEventListener("toggle", ev => {
  const el = ev.target; if (!el.matches || !el.matches("details.fold")) return;
  const o = PK.foldOpen(); el.open ? o.add(el.dataset.fold) : o.delete(el.dataset.fold);
  try { localStorage.setItem(PK.FOLD_KEY, JSON.stringify([...o])); } catch (err) {}
}, true);

/* 말풍선: data-tip 에 커서를 올리면 */
(() => {
  const tipEl = document.createElement("div"); tipEl.id = "tip";
  const mount = () => document.body.appendChild(tipEl);
  document.body ? mount() : document.addEventListener("DOMContentLoaded", mount);
  document.addEventListener("mouseover", ev => {
    const t = ev.target.closest && ev.target.closest("[data-tip]");
    if (!t) { tipEl.classList.remove("on"); return; }
    tipEl.textContent = t.dataset.tip; tipEl.classList.add("on");
  });
  document.addEventListener("mousemove", ev => {
    if (!tipEl.classList.contains("on")) return;
    const w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 16;
    if (x + w > innerWidth - 8) x = ev.clientX - w - 10;
    if (y + h > innerHeight - 8) y = ev.clientY - h - 10;
    tipEl.style.left = Math.max(8, x) + "px"; tipEl.style.top = Math.max(8, y) + "px";
  });
  document.addEventListener("scroll", () => tipEl.classList.remove("on"), true);
})();
