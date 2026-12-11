/* 출처 꼬리표 — 출처는 자유 글, 링크 주소, {text, href}, 또는 그 목록.
 * 링크면 주소의 호스트로 이름을 붙인다(vocab.link_labels: "slack.com" → "슬랙" 같은 기본값, 프로젝트가 바꿀 수 있다). */
PK.srcList = src => (Array.isArray(src) ? src : src ? [src] : []).filter(Boolean)
  .map(s => typeof s === "string" ? (PK.isUrl(s) ? { text: "", href: s } : { text: s }) : s);
PK.linkLabel = href => {
  try {
    const host = new URL(href, location.href).hostname;
    for (const [k, v] of Object.entries((PK.V && PK.V.link_labels) || {})) if (host.includes(k)) return v;
    return host.replace(/^www\./, "");
  } catch (e) { return "링크"; }
};
/* 첫 링크 주소 (카드 전체를 누르면 열 곳) */
PK.srcHref = src => (PK.srcList(src).find(s => s.href) || {}).href || "";
/* 말풍선용 한 줄 */
PK.srcText = src => PK.srcList(src).map(s => s.text || PK.linkLabel(s.href)).join(" · ");
PK.srcTags = (src, opts = {}) => PK.srcList(src).map(s => {
  const e = PK.esc;
  if (s.href) return `<a class="srctag s" href="${e(s.href)}" target="_blank" rel="noopener"${PK.tip([s.text || s.href])}>${e(s.text && s.text.length <= 14 ? s.text : PK.linkLabel(s.href))} ↗</a>`;
  return opts.plain ? e(s.text) : `<span class="srctag m"${PK.tip(["출처: " + s.text])}>${e(s.text.length > 22 ? s.text.slice(0, 21) + "…" : s.text)}</span>`;
}).join("");
