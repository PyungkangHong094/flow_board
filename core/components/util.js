/* pk 공통 도구 — 모든 부품이 쓴다 */
const PK = window.PK = window.PK || {};
/* 낱말(상태 이름·모양, 기본 단계, 링크 이름표). 생성기가 window.PK_V 로 넣는다 */
PK.V = window.PK_V || { states: {}, state_alias: {}, stages: [], link_labels: {} };
PK.$ = id => document.getElementById(id);
PK.esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
/* "YYYY-MM-DD" 또는 "YYYY-MM-DD HH:MM" 을 보는 사람의 현지 시각으로 읽는다 */
PK.toDate = s => { const t = String(s || ""); return new Date(t.length <= 10 ? t + "T00:00:00" : t.replace(" ", "T") + (t.length <= 16 ? ":00" : "")); };
PK.ago = s => {
  if (!s) return "기록 없음";
  const m = Math.round((Date.now() - PK.toDate(s).getTime()) / 60000);
  if (m < 1) return "방금"; if (m < 60) return m + "분 전"; if (m < 1440) return Math.round(m / 60) + "시간 전";
  return Math.round(m / 1440) + "일 전";
};
PK.shortAt = s => s ? s.slice(5, 16).replace("-", "/") : "";
PK.tip = lines => { const t = lines.filter(Boolean).join("\n"); return t ? ` data-tip="${PK.esc(t)}"` : ""; };
PK.saidBy = x => x.by ? `말한 사람: ${x.by}${x.by_at ? ` · ${PK.shortAt(x.by_at)}` : ""}` : "";
PK.pad = n => String(n).padStart(2, "0");
PK.isUrl = s => /^https?:\/\//.test(String(s || ""));
/* 점 경로로 값 꺼내기: "project.name", "page.blocks#"(= 길이) */
PK.get = (d, path) => {
  if (!path) return d;
  const len = path.endsWith("#"), p = len ? path.slice(0, -1) : path;
  const v = p.split(".").reduce((o, k) => (o == null ? o : o[k]), d);
  return len ? (v || []).length : v;
};
/* 설정 글 안의 {경로} 를 데이터 값으로 바꾼다 */
PK.fill = (d, s) => String(s ?? "").replace(/\{([\w.#]+)\}/g, (_, p) => { const v = PK.get(d, p); return v == null ? "" : v; });
/* 블록 그리개 모음: PK.B[블록 종류] = (데이터 전체, 블록) => HTML */
PK.B = PK.B || {};
/* 그린 뒤에 할 일(화살표 긋기, 그림 그리기) */
PK.after = [];
