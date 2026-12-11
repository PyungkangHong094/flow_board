/* 실시간 칸 (선택) — 정적 데이터 위에, 주소에서 받은 JSON 을 덮어 보여 준다.
 * 블록: {type:"live", url:"/live/x", interval:60, list:"items", fields:{title:"name", sub:"subject", at:"at"},
 *        basis:{field:"sha", value:"abc1234", label:"이 판의 기준"}}
 * - 주소는 같은 출처(상대 경로)를 권한다. 비밀값·내부 주소는 페이지에 쓰지 말고 배포 쪽에서 이어 준다(예: 리버스 프록시).
 * - 못 받으면 조용히 "실시간 정보 없음"으로 둔다. 정적 판은 그대로 읽힌다. */
PK.live = { timers: {} };
PK.B.live = (d, b) => {
  const id = "lv-" + b._id;
  PK.after.push(() => PK.liveStart(id, b));
  return `<div class="nowbox" id="${PK.esc(id)}"><h3>${PK.esc(b.heading || "지금")} <span class="live stale"><i></i><span class="lv-at">실시간 정보 기다리는 중</span></span></h3><div class="lv-body muted">아직 받지 못했습니다.</div></div>`;
};
PK.liveStart = (id, b) => {
  const tick = () => fetch(b.url, { cache: "no-store" }).then(r => r.ok ? r.json() : null).then(j => j && PK.liveDraw(id, b, j)).catch(() => {});
  tick();
  clearInterval(PK.live.timers[id]);
  PK.live.timers[id] = setInterval(tick, (b.interval || 60) * 1000);
};
PK.liveDraw = (id, b, j) => {
  const box = PK.$(id); if (!box) return;
  const e = PK.esc, f = b.fields || {}, list = PK.get(j, b.list || "items") || [];
  const at = PK.get(j, b.updated || "updated_at");
  box.querySelector(".live").classList.remove("stale");
  box.querySelector(".lv-at").textContent = "실시간" + (at ? " · " + at + " 기준" : "");
  let msg = "";
  if (b.basis && list.length) {
    const cur = PK.get(list[0], b.basis.field);
    msg = cur === b.basis.value
      ? `<div class="fresh-msg">${e(b.basis.label || "이 판")}은 지금 값(${e(cur)})까지 반영돼 있습니다.</div>`
      : `<div class="stale-msg">${e(b.basis.label || "이 판")}은 ${e(b.basis.value)} 기준입니다. 지금 값은 ${e(cur)}이고 아직 반영하지 않았습니다.</div>`;
  }
  box.querySelector(".lv-body").classList.remove("muted");
  box.querySelector(".lv-body").innerHTML = msg + list.slice(0, b.max || 12).map(x => `<div class="cm"><span>${e(PK.get(x, f.at || "at") || "")}</span><span><b>${e(PK.get(x, f.title || "title") || "")}</b></span><span>${e(PK.get(x, f.sub || "sub") || "")}</span></div>`).join("");
};
