/* ---------- Mock exam tab: the multiple-choice exam (50 items, 1 hour, weak-spot report) ---------- */
(function(){
const N = 50, MINS = 60;
const BANK = DATA.filter(q => q.y === "mcq" && q.c && q.c.length >= 2);
const tabBtn = $("tabMock");
if (!BANK.length || !tabBtn) return;
const BYID = Object.fromEntries(BANK.map(q => [q.i, q]));
const TORD = TOPICS.map(t => t[0]), TNM = Object.fromEntries(TOPICS.map(([k, n]) => [k, n]));
const prefs = Object.assign({ mode: "mcq", fresh: true }, store.get("pfr_mcqprefs", {}));
const seen = store.get("pfr_mcqseen", {});        // {id: times shown in a mock}
const past = store.get("pfr_mcqhist", []);        // [{d, s, n, sec}]
let run = store.get("pfr_mcqrun", null);          // {ids, ans, flag, cur, used, done}
let tick = 0, t0 = 0, confirmArm = false, filt = "all";
const persist = () => store.set("pfr_mcqrun", run);
const fmt = s => { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
const TAB = $("mockTab");

/* ---- mode switch: essay problems (mock.js) or this exam ---- */
function setMode(m){
  prefs.mode = m; store.set("pfr_mcqprefs", prefs);
  TAB.classList.toggle("mode-mcq", m === "mcq"); TAB.classList.toggle("mode-essay", m === "essay");
  TAB.querySelectorAll(".mmode [data-mode]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.mode === m)));
  if (m === "mcq") { const p = $("mPause"); if (p && !$("mRun").hidden && !$("mRun").classList.contains("paused") && !p.hidden) p.click(); show(run && !run.done ? "setup" : null); }
}
TAB.querySelector(".mmode").addEventListener("click", e => { const b = e.target.closest("[data-mode]"); if (b) setMode(b.dataset.mode); });

/* ---- picking 50 items: each topic in proportion to its share of the bank (at least one each) ---- */
function pick(){
  const by = {}; BANK.forEach(q => (by[q.t] = by[q.t] || []).push(q));
  const ts = TORD.filter(t => by[t]), tot = BANK.length;
  const quota = Object.fromEntries(ts.map(t => [t, Math.max(1, Math.floor(N * by[t].length / tot))]));
  let left = N - ts.reduce((a, t) => a + quota[t], 0);
  const rem = ts.map(t => [t, N * by[t].length / tot - quota[t]]).sort((a, b) => b[1] - a[1]);   // what each topic is still owed
  for (let k = 0; left > 0; k = (k + 1) % rem.length) { const t = rem[k][0]; if (quota[t] < by[t].length) { quota[t]++; left--; } }
  while (left < 0) { const t = ts.slice().sort((a, b) => quota[b] - quota[a])[0]; quota[t]--; left++; }
  const ids = [];
  ts.forEach(t => {
    const pool = shuffle(by[t]).sort((a, b) => prefs.fresh ? (seen[a.i] || 0) - (seen[b.i] || 0) : 0);
    pool.slice(0, quota[t]).forEach(q => ids.push(q.i));
  });
  return ids;                                    // in syllabus order, as an exam usually runs
}
function start(ids){
  ids = ids || pick();
  run = { ids, ans: ids.map(() => null), flag: ids.map(() => false), cur: 0, used: 0, done: false, mins: ids.length === N ? MINS : Math.max(5, Math.round(ids.length * 1.2)) };
  ids.forEach(i => { seen[i] = (seen[i] || 0) + 1; }); store.set("pfr_mcqseen", seen);
  persist(); show("run");
}

/* ---- views ---- */
function show(v){
  if (!v) v = run && run.done ? "done" : run ? "run" : "setup";
  stopClock();
  $("xSetup").hidden = v !== "setup"; $("xRun").hidden = v !== "run"; $("xDone").hidden = v !== "done";
  if (v === "setup") renderSetup();
  if (v === "run") { renderItem(); if (!$("xRun").classList.contains("paused")) startClock(); }
  if (v === "done") renderResults();
}
function renderSetup(){
  $("xBankCt").textContent = BANK.length;
  $("xTopicCt").textContent = new Set(BANK.map(q => q.t)).size;
  $("xFresh").checked = prefs.fresh;
  const ns = Object.keys(seen).filter(k => BYID[k]).length;
  $("xSeenCt").textContent = ns ? `(${ns} seen so far)` : "";
  const live = run && !run.done;
  $("xStart").textContent = live ? `Resume (${fmt(run.mins * 60 - run.used)} left)` : "Start the exam";
  $("xNew").hidden = !live;
  $("xPast").innerHTML = past.length ? `<div class="lbl">Past exams</div><div class="xpast">${past.slice(-6).reverse().map(p => `<span><b>${p.s}/${p.n}</b>${Math.round(100 * p.s / p.n)}% · ${new Date(p.d).toLocaleDateString(undefined, { month: "short", day: "numeric" })} · ${fmt(p.sec)}</span>`).join("")}</div>` : "";
}
$("xFresh").onchange = () => { prefs.fresh = $("xFresh").checked; store.set("pfr_mcqprefs", prefs); };
$("xStart").onclick = () => { if (run && !run.done) show("run"); else start(); };
$("xNew").onclick = () => { run = null; start(); };

/* ---- one item ---- */
function renderItem(){
  const i = run.cur, q = BYID[run.ids[i]], a = run.ans[i];
  $("xQno").textContent = `Item ${i + 1} of ${run.ids.length}`;
  const n = run.ans.filter(x => x !== null).length;
  $("xAnsCt").textContent = `${n} answered · ${run.flag.filter(Boolean).length} marked`;
  $("xProg").style.width = (100 * n / run.ids.length) + "%";
  if (!q) { $("xStem").textContent = "This item is no longer in the bank."; $("xChoices").innerHTML = ""; }
  else {
    $("xTags").innerHTML = `<span class="tag">${esc0(TNM[q.t] || q.t)}</span>`;
    $("xStem").innerHTML = escL(q.q);
    $("xChoices").innerHTML = q.c.map((c, k) => `<button class="choice${k === a ? " sel" : ""}" data-i="${k}" aria-pressed="${k === a}"><span class="L">${LETTERS[k]}.</span><span>${esc0(c)}</span>${k > 8 ? "" : `<kbd class="kh" aria-hidden="true">${k + 1}</kbd>`}</button>`).join("");
  }
  $("xFlag").setAttribute("aria-pressed", String(run.flag[i]));
  $("xFlag").textContent = run.flag[i] ? "Marked for review ✓" : "Mark for review";
  $("xPrev").disabled = i === 0;
  $("xNext").textContent = i === run.ids.length - 1 ? "Review and submit" : "Next →";
  $("xNav").innerHTML = run.ids.map((_, k) => `<button class="${run.ans[k] !== null ? "a" : ""}${run.flag[k] ? " f" : ""}${k === i ? " c" : ""}" data-go="${k}" aria-label="Item ${k + 1}${run.ans[k] !== null ? ", answered" : ""}${run.flag[k] ? ", marked" : ""}">${k + 1}</button>`).join("");
  disarm();
}
function go(k){ if (k < 0 || k >= run.ids.length) return; run.cur = k; persist(); renderItem(); const r = $("xRun").getBoundingClientRect(); if (r.top < 0) scrollTo({ top: scrollY + r.top - 10 }); }
function choose(k){
  const q = BYID[run.ids[run.cur]]; if (!q || k < 0 || k >= q.c.length || $("xRun").classList.contains("paused")) return false;
  run.ans[run.cur] = run.ans[run.cur] === k ? null : k; persist(); renderItem(); return true;
}
$("xChoices").addEventListener("click", e => { const b = e.target.closest("[data-i]"); if (b) choose(+b.dataset.i); });
$("xNav").addEventListener("click", e => { const b = e.target.closest("[data-go]"); if (b) go(+b.dataset.go); });
$("xPrev").onclick = () => go(run.cur - 1);
$("xNext").onclick = () => { if (run.cur === run.ids.length - 1) $("xSubmit").click(); else go(run.cur + 1); };
$("xFlag").onclick = () => { run.flag[run.cur] = !run.flag[run.cur]; persist(); renderItem(); };

/* ---- submitting: a second click confirms when items are blank or marked ---- */
function disarm(){ confirmArm = false; $("xConfirm").hidden = true; $("xSubmit").textContent = "Submit"; }
$("xSubmit").onclick = () => {
  const blank = run.ans.filter(x => x === null).length, marked = run.flag.filter(Boolean).length;
  if ((blank || marked) && !confirmArm) {
    confirmArm = true; $("xSubmit").textContent = "Submit now";
    $("xConfirm").hidden = false;
    $("xConfirm").innerHTML = `${blank ? `<b>${blank}</b> item${blank > 1 ? "s are" : " is"} still blank` : ""}${blank && marked ? " and " : ""}${marked ? `<b>${marked}</b> ${marked > 1 ? "are" : "is"} marked for review` : ""}. Click <b>Submit now</b> to finish anyway, or use the item numbers below to go back.`;
    $("xConfirm").scrollIntoView({ block: "nearest", behavior: "smooth" }); return;
  }
  submit(false);
};
function submit(timeUp){
  stopClock(); run.done = true; run.timeUp = !!timeUp;
  const qs = run.ids.map(i => BYID[i]);
  let s = 0;
  qs.forEach((q, k) => { if (!q) return; const a = run.ans[k]; if (a === q.a) s++; if (a !== null && typeof record === "function") record(q, a); });
  run.score = s;
  past.push({ d: Date.now(), s, n: run.ids.length, sec: Math.round(run.used) }); if (past.length > 30) past.shift();
  store.set("pfr_mcqhist", past); filt = "all"; persist(); show("done");
  scrollTo({ top: Math.max(0, TAB.offsetTop - 12) });
}

/* ---- clock: counts while the page is open, stops on Pause or when the page is hidden ---- */
function drawClock(){
  const lim = run.mins * 60, r = lim - run.used, c = $("xClock");
  $("xTime").textContent = fmt(r);
  c.classList.toggle("low", r <= 300);
  $("xRing").style.strokeDashoffset = (97.4 * Math.min(1, run.used / lim)).toFixed(2);
  c.setAttribute("aria-label", `${fmt(r)} left`);
  c.setAttribute("aria-live", Math.round(r) === 300 || Math.round(r) === 60 ? "polite" : "off");
}
function startClock(){
  stopClock(); if (!run || run.done) return; t0 = performance.now(); const base = run.used;
  tick = setInterval(() => {
    run.used = base + (performance.now() - t0) / 1000;
    if (run.used >= run.mins * 60) { run.used = run.mins * 60; drawClock(); submit(true); return; }
    drawClock(); if (Math.round(run.used * 4) % 20 === 0) persist();
  }, 250);
  drawClock();
}
function stopClock(){ if (tick) { clearInterval(tick); tick = 0; if (run) persist(); } }
function setPaused(on){
  $("xRun").classList.toggle("paused", on); $("xClock").classList.toggle("paused", on);
  $("xPausedMsg").hidden = !on; $("xPause").setAttribute("aria-pressed", String(on)); $("xPause").textContent = on ? "Resume" : "Pause";
  if (on) stopClock(); else startClock();
}
$("xPause").onclick = () => setPaused(!$("xRun").classList.contains("paused"));
document.addEventListener("visibilitychange", () => { if (document.hidden && tick) setPaused(true); });
addEventListener("pagehide", () => { if (tick) { stopClock(); } });

/* ---- results ---- */
function keysOf(q){
  const out = new Set(); String((q.q || "") + " " + (q.e || "")).replace(MRX, (m, k) => { k.split(",").forEach(x => { x = x.trim().split("#")[0]; if (CODAL[x]) out.add(x); }); return m; });
  return [...out];
}
function renderResults(){
  const qs = run.ids.map(i => BYID[i]), n = run.ids.length, s = run.score ?? 0, pct = Math.round(100 * s / n);
  const blank = run.ans.filter(x => x === null).length;
  const band = pct >= 85 ? "Excellent" : pct >= 75 ? "Good" : pct >= 60 ? "Passing" : "Needs work";
  $("xScore").innerHTML = `<div class="xbig"><b>${s}</b><span>/ ${n}</span></div><div><h2 id="xDoneH">${pct}% · ${band}</h2><p class="mlede">${run.timeUp ? "Time ran out and the exam was submitted for you. " : ""}${fmt(run.used)} used of ${run.mins} minutes · ${n - s - blank} wrong · ${blank} blank. The answers also count toward your Quiz-tab history.</p></div>`;
  // by topic
  const T = {}; qs.forEach((q, k) => { if (!q) return; const r = T[q.t] = T[q.t] || { n: 0, ok: 0 }; r.n++; if (run.ans[k] === q.a) r.ok++; });
  const rows = Object.entries(T).sort((a, b) => (a[1].ok / a[1].n) - (b[1].ok / b[1].n) || (b[1].n - b[1].ok) - (a[1].n - a[1].ok) || TORD.indexOf(a[0]) - TORD.indexOf(b[0]));
  const allOk = rows.filter(([, r]) => r.ok === r.n).map(([t]) => TNM[t] || t);
  $("xByTopic").innerHTML = `<div class="xtop">${rows.filter(([, r]) => r.ok < r.n).map(([t, r]) => { const p = Math.round(100 * r.ok / r.n); return `<div class="xtr${r.ok < r.n ? " miss" : ""}"><span class="xtn">${esc0(TNM[t] || t)}</span><span class="xtb" aria-hidden="true"><i style="width:${p}%"></i></span><span class="xts">${r.ok}/${r.n}</span>${document.getElementById(t) ? `<button class="mlink" data-sec="${t}">Review</button>` : "<span></span>"}</div>`; }).join("")}</div>${allOk.length ? `<p class="tiny xok"><b>All right in:</b> ${allOk.map(esc0).join(" · ")}</p>` : ""}`;
  // articles behind the misses
  const A = {}; qs.forEach((q, k) => { if (!q || run.ans[k] === q.a) return; keysOf(q).forEach(x => { A[x] = (A[x] || 0) + 1; }); });
  const arts = Object.entries(A).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], undefined, { numeric: true })).slice(0, 14);
  $("xByArt").innerHTML = arts.length ? `<p class="tiny">Tap an article to read it. The number is how many missed items cite it.</p><div class="xarts">${arts.map(([k, c]) => `<span class="xart"><span class="cref" role="button" tabindex="0" data-k="${esc0(k)}">${esc0(CODAL[k].l.replace(/^Family Code, /, "FC ").replace(/^Civil Code, /, "NCC "))}</span>${c > 1 ? `<em>×${c}</em>` : ""}</span>`).join("")}</div>` : `<p class="tiny">${s === n ? "No misses. Nothing to review here." : "The missed items do not cite specific articles."}</p>`;
  // filter + review list
  const cnt = { all: n, wrong: qs.filter((q, k) => q && run.ans[k] !== null && run.ans[k] !== q.a).length, blank, marked: run.flag.filter(Boolean).length, right: s };
  $("xFilter").innerHTML = [["all", "All"], ["wrong", "Wrong"], ["blank", "Blank"], ["marked", "Marked"], ["right", "Right"]].filter(([k]) => k === "all" || cnt[k]).map(([k, l]) => `<button class="ghost" data-f="${k}" aria-pressed="${filt === k}">${l} <em class="tiny">${cnt[k]}</em></button>`).join("");
  $("xRev").innerHTML = qs.map((q, k) => {
    if (!q) return "";
    const a = run.ans[k], st = a === null ? "blank" : a === q.a ? "right" : "wrong";
    if (filt !== "all" && !(filt === st || (filt === "marked" && run.flag[k]))) return "";
    const ch = q.c.map((c, j) => `<div class="choice${j === q.a ? " right" : j === a ? " wrong" : ""}"><span class="L">${LETTERS[j]}.</span><span>${esc0(c)}${(j === q.a || j === a) ? cwHTML(q, j, a) : ""}</span></div>`).join("");
    return `<details class="xitem ${st}"${st !== "right" && filt !== "all" ? " open" : ""}><summary><span class="xno">${k + 1}</span><span class="xmk ${st}">${st === "right" ? "Right" : st === "wrong" ? `Wrong · ${LETTERS[a]}` : "Blank"}</span>${run.flag[k] ? `<span class="xmk f">Marked</span>` : ""}<span class="xq">${esc0(plain(q.q).slice(0, 140))}${plain(q.q).length > 140 ? "…" : ""}</span></summary>`+
      `<div class="xin"><div class="tags"><span class="tag">${esc0(TNM[q.t] || q.t)}</span><span class="tag">${esc0(q.s || "")}</span></div><div class="xstem">${escL(q.q)}</div><div class="choices">${ch}</div><div class="xexp"><div class="xcap">Answer: ${LETTERS[q.a]}. ${esc0(q.c[q.a])}</div>${xplHTML(q)}</div>${document.getElementById(q.t) ? `<p class="tiny"><button class="mlink" data-sec="${q.t}">Read the topic in the reviewer</button></p>` : ""}</div></details>`;
  }).join("") || `<p class="tiny">No items in this group.</p>`;
  $("xRetry").hidden = !(n - s);
}
$("xFilter").addEventListener("click", e => { const b = e.target.closest("[data-f]"); if (!b) return; filt = b.dataset.f; renderResults(); });
$("xDone").addEventListener("click", e => { const b = e.target.closest("[data-sec]"); if (!b) return; setTab("rev"); goTo(document.getElementById(b.dataset.sec)); });
$("xAgain").onclick = () => { run = null; start(); };
$("xRetry").onclick = () => { const ids = run.ids.filter((i, k) => !BYID[i] || run.ans[k] !== BYID[i].a); run = null; start(ids); };

/* ---- keys ---- */
document.addEventListener("keydown", e => {
  if (TAB.hidden || $("xRun").hidden || prefs.mode !== "mcq" || !run || run.done || e.ctrlKey || e.metaKey || e.altKey) return;
  if (!$("ovl").hidden || (typeof CP !== "undefined" && !CP.hidden)) return;
  const t = e.target, tag = t.tagName;
  if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA" || t.isContentEditable) return;
  if ((e.key === "Enter" || e.key === " ") && tag === "BUTTON") return;
  const k = e.key.toLowerCase();
  if (/^[1-9]$/.test(k)) { if (choose(+k - 1)) e.preventDefault(); }
  else if (k.length === 1 && "abcdef".includes(k)) { if (choose("abcdef".indexOf(k))) e.preventDefault(); }
  else if (k === "m") { e.preventDefault(); $("xFlag").click(); }
  else if (e.key === "ArrowRight") { e.preventDefault(); go(run.cur + 1); }
  else if (e.key === "ArrowLeft") { e.preventDefault(); go(run.cur - 1); }
});

setMode(prefs.mode === "essay" ? "essay" : "mcq");
if (run && !run.done) $("xRun").classList.add("paused"), $("xClock").classList.add("paused"), $("xPausedMsg").hidden = false, $("xPause").setAttribute("aria-pressed", "true"), $("xPause").textContent = "Resume";
show();
window.mcqMock = { start, submit: () => submit(false), get run(){ return run; }, pick };
})();
