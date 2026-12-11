/* 범례 — 상태 낱말 → 상자 견본. 낱말과 이름표는 vocab.states 에서 온다.
 * states: ["merged","code",…] 처럼 이름 목록, 또는 {이름: 화면 글} (이 블록에서만 글을 바꿀 때) */
PK.legend = (states, note) => {
  const V = PK.V || { states: {} };
  const list = Array.isArray(states) ? states.map(k => [k, PK.stateLabel(k)])
    : states ? Object.entries(states) : Object.entries(V.states).map(([k, v]) => [k, v.label]);
  const items = list.map(([k, v]) => `<span><span class="box ${PK.look(k)}">${PK.esc(v)}</span></span>`).join("");
  const guess = `<span><span class="box guess">점선</span></span>`;
  return `<div class="legend"><b>읽는 법</b>${items}${guess}${note ? `<span class="muted">${PK.esc(note)}</span>` : ""}</div>`;
};
PK.B = PK.B || {};
PK.B.legend = (d, b) => PK.legend(b.states, b.note);
