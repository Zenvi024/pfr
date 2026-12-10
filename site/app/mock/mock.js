/* ---------- Mock exam tab: timed essay practice (one problem, N minutes, then the model answer) ---------- */
(function(){
const MOCK = __MOCK__;
const tabBtn = $("tabMock");
if (!MOCK.length) { if (tabBtn) tabBtn.hidden = true; return; }
const BYID = Object.fromEntries(MOCK.map(m => [m.i, m]));
const KINDS = [["sit", "Recitation & midterm situationers"], ["bar", "Bar / QuAMTO"], ["new", "New problems"]];
const MINS = [3, 5, 8, 10, 0];
const NUMS = [1, 3, 5, 10, 20];
const TNAME = Object.fromEntries(TOPICS.map(([k, n]) => [k, n]));
const prefs = Object.assign({ kinds: ["sit", "bar", "new"], topics: TOPICS.map(t => t[0]), mins: 5, n: 5, fresh: false }, store.get("pfr_mockprefs", {}));
const done = store.get("pfr_mockdone", {});   // {id: {t: text, g: grade, w: words, s: seconds, d: timestamp}}
const savePrefs = () => store.set("pfr_mockprefs", prefs);
const saveDone = () => store.set("pfr_mockdone", done);
let run = store.get("pfr_mockrun", null);       // {ids, i, mins, used, revealed, text, grade, results}
let tick = 0, t0 = 0;
const words = s => (String(s).trim().match(/\S+/g) || []).length;
const fmt = s => { const neg = s < 0; s = Math.abs(Math.round(s)); return (neg ? "+" : "") + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
const paras = s => String(s).split(/\n+/).filter(Boolean).map(p => `<p>${escL(p)}</p>`).join("");

/* ---- set-up ---- */
function pool(){
  return MOCK.filter(m => prefs.kinds.includes(m.k) && prefs.topics.includes(m.t) && !(prefs.fresh && done[m.i]));
}
function renderSetup(){
  const cnt = k => MOCK.filter(m => m.k === k).length;
  $("mKinds").innerHTML = KINDS.map(([k, l]) => `<label class="chip"><input type="checkbox" data-k="${k}" ${prefs.kinds.includes(k) ? "checked" : ""}><span>${l} <em class="tiny">${cnt(k)}</em></span></label>`).join("");
  $("mTopics").innerHTML = TOPICS.filter(([k]) => MOCK.some(m => m.t === k)).map(([k, n, r]) => {
    const c = MOCK.filter(m => m.t === k).length;
    return `<label class="chip"><input type="checkbox" data-t="${k}" ${prefs.topics.includes(k) ? "checked" : ""}><span>${esc0(n)} <em class="tiny">${c}</em></span></label>`;
  }).join("");
  $("mMins").innerHTML = MINS.map(m => `<button class="ghost" data-m="${m}" aria-pressed="${prefs.mins === m}">${m ? m + " min" : "No limit"}</button>`).join("");
  $("mNum").innerHTML = NUMS.map(n => `<button class="ghost" data-n="${n}" aria-pressed="${prefs.n === n}">${n}</button>`).join("");
  $("mFresh").checked = prefs.fresh;
  const nd = Object.keys(done).filter(k => BYID[k]).length;
  $("mDoneCt").textContent = nd ? `(${nd} so far)` : "";
  $("mHistBtn").hidden = !nd;
  $("mPoolCt").textContent = pool().length;
  $("mStart").disabled = !pool().length;
  const res = run && run.i < run.ids.length;
  $("mStart").textContent = res ? `Resume (problem ${run.i + 1} of ${run.ids.length})` : "Start";
  let nb = $("mNew"); if (res && !nb) { nb = document.createElement("button"); nb.className = "ghost"; nb.id = "mNew"; nb.textContent = "Start a new sitting"; $("mStart").before(nb); }
  if (!res && nb) nb.remove();
}
$("mSetup").addEventListener("change", e => {
  const i = e.target;
  if (i.dataset.k) prefs.kinds = KINDS.map(k => k[0]).filter(k => $("mKinds").querySelector(`[data-k="${k}"]`).checked);
  if (i.dataset.t) prefs.topics = [...$("mTopics").querySelectorAll("[data-t]")].filter(x => x.checked).map(x => x.dataset.t);
  if (i.id === "mFresh") prefs.fresh = i.checked;
  savePrefs(); renderSetup();
});
$("mSetup").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.m) { prefs.mins = +b.dataset.m; savePrefs(); renderSetup(); }
  else if (b.dataset.n) { prefs.n = +b.dataset.n; savePrefs(); renderSetup(); }
  else if (b.id === "mAllT") { prefs.topics = TOPICS.map(t => t[0]); savePrefs(); renderSetup(); }
  else if (b.id === "mNoT") { prefs.topics = []; savePrefs(); renderSetup(); }
  else if (b.id === "mStart") { if (run && run.i < run.ids.length) show("run"); else start(); }
  else if (b.id === "mNew") { run = null; store.set("pfr_mockrun", null); start(); }
  else if (b.id === "mHistBtn") history();
});
function start(){
  const p = pool().slice();
  for (let i = p.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
  run = { ids: p.slice(0, prefs.n).map(m => m.i), i: 0, mins: prefs.mins, used: 0, revealed: false, text: "", grade: null, results: [] };
  persist(); show("run");
}
const persist = () => store.set("pfr_mockrun", run);

/* ---- one problem ---- */
function show(view){
  stopClock();
  $("mSetup").hidden = view !== "setup"; $("mRun").hidden = view !== "run"; $("mDone").hidden = view !== "done";
  if (view === "setup") renderSetup();
  if (view === "run") renderProblem();
  scrollTo({ top: Math.max(0, $("mockTab").offsetTop - 12) });
}
function renderProblem(){
  const m = BYID[run.ids[run.i]];
  if (!m) { run.i++; if (run.i >= run.ids.length) return finish(); return renderProblem(); }
  $("mQno").textContent = `Problem ${run.i + 1} of ${run.ids.length}`;
  $("mProg").style.width = (100 * run.i / run.ids.length) + "%";
  $("mTags").innerHTML = `<span class="tag">${esc0(TNAME[m.t] || m.t)}</span><span class="tag">${esc0(m.src)}</span>`;
  $("mProb").innerHTML = paras(m.q);
  $("mAns").innerHTML = m.a.map(p => `<p>${escL(p)}</p>`).join("") + (document.getElementById(m.t) ? `<p class="tiny"><button class="mlink" data-sec="${m.t}">Read the topic in the reviewer</button></p>` : "");
  $("mSrc").textContent = m.src;
  $("mText").value = run.text || "";
  $("mText").readOnly = run.revealed;
  $("mWords").textContent = words(run.text) + " words";
  $("mGrades").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(run.grade === +b.dataset.g)));
  $("mNext").textContent = run.i + 1 < run.ids.length ? "Next problem" : "Finish";
  $("mNext").disabled = run.grade === null;
  const tu = $("mTimeUp"); if (tu) tu.remove();
  setRevealed(run.revealed, false);
  $("mRun").classList.remove("paused"); $("mPausedMsg").hidden = true; $("mPause").setAttribute("aria-pressed", "false"); $("mPause").textContent = "Pause";
  $("mPause").hidden = run.revealed;
  drawClock();
  if (!run.revealed) { startClock(); setTimeout(() => $("mText").focus({ preventScroll: true }), 30); }
}
function setRevealed(on, scroll){
  $("mModel").hidden = !on; $("mGrid").classList.toggle("shown", on);
  $("mBarWrite").hidden = on; $("mBarGrade").hidden = !on; $("mPause").hidden = on;
  $("mText").readOnly = on;
  if (on && scroll) $("mModel").scrollIntoView({ block: "nearest", behavior: "smooth" });
}
function reveal(timeUp){
  if (run.revealed) return;
  stopClock(); run.revealed = true; run.text = $("mText").value; persist();
  setRevealed(true, true); drawClock();
  if (timeUp) $("mBarGrade").insertAdjacentHTML("beforebegin", `<div class="mtimeup" id="mTimeUp">Time's up. Your answer is locked as written; compare it with the model answer.</div>`);
}
$("mReveal").onclick = () => reveal(false);
$("mText").addEventListener("input", () => { run.text = $("mText").value; $("mWords").textContent = words(run.text) + " words"; persist(); });
$("mText").addEventListener("keydown", e => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); reveal(false); } });
$("mGrades").addEventListener("click", e => {
  const b = e.target.closest("[data-g]"); if (!b) return;
  run.grade = +b.dataset.g; persist();
  $("mGrades").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
  $("mNext").disabled = false; $("mNext").focus();
});
$("mNext").onclick = () => {
  const m = BYID[run.ids[run.i]];
  const rec = { t: run.text, g: run.grade, w: words(run.text), s: Math.round(run.used), d: Date.now() };
  done[m.i] = rec; saveDone();
  run.results.push(Object.assign({ i: m.i }, rec));
  run.i++; run.used = 0; run.revealed = false; run.text = ""; run.grade = null; persist();
  if (run.i >= run.ids.length) finish(); else { renderProblem(); scrollTo({ top: Math.max(0, $("mockTab").offsetTop - 12) }); }
};
$("mAns").addEventListener("click", e => {
  const b = e.target.closest("[data-sec]"); if (!b) return;
  setTab("rev"); goTo(document.getElementById(b.dataset.sec));
});
$("mQuit").onclick = () => { if (run && run.results.length) finish(); else { run = null; persist(); show("setup"); } };

/* ---- clock ---- */
function remaining(){ return run.mins ? run.mins * 60 - run.used : run.used; }
function drawClock(){
  const c = $("mClock"), r = remaining(), lim = run.mins * 60;
  $("mTime").textContent = run.mins ? fmt(Math.max(0, r)) : fmt(r);
  c.classList.toggle("low", !!run.mins && r <= 60 && !run.revealed);
  c.classList.toggle("up", !run.mins || run.revealed);
  $("mRing").style.strokeDashoffset = run.mins ? (97.4 * Math.min(1, run.used / lim)).toFixed(2) : 0;
  c.setAttribute("aria-label", run.mins ? `${fmt(Math.max(0, r))} left` : `${fmt(r)} elapsed`);
  if (run.mins && r === 60 && !run.revealed) c.setAttribute("aria-live", "polite"); else c.setAttribute("aria-live", "off");
}
function startClock(){
  stopClock(); t0 = performance.now(); const base = run.used;
  tick = setInterval(() => {
    run.used = base + (performance.now() - t0) / 1000;
    if (run.mins && run.used >= run.mins * 60) { run.used = run.mins * 60; drawClock(); persist(); reveal(true); return; }
    drawClock();
    if (Math.round(run.used) % 5 === 0) persist();
  }, 250);
}
function stopClock(){ clearInterval(tick); tick = 0; }
$("mPause").onclick = () => {
  const on = !$("mRun").classList.contains("paused");
  $("mRun").classList.toggle("paused", on); $("mClock").classList.toggle("paused", on);
  $("mPausedMsg").hidden = !on; $("mText").style.visibility = on ? "hidden" : "";
  $("mPause").setAttribute("aria-pressed", String(on)); $("mPause").textContent = on ? "Resume" : "Pause";
  if (on) { stopClock(); persist(); } else { startClock(); $("mText").focus({ preventScroll: true }); }
};

/* ---- results ---- */
const GL = ["Missed", "Partly", "Got it"];
function item(r){
  const m = BYID[r.i]; if (!m) return "";
  return `<details><summary><span class="mg g${r.g}">${GL[r.g] ?? "Not graded"}</span><b>${esc0(plain(m.q).slice(0, 110))}${plain(m.q).length > 110 ? "…" : ""}</b><span class="tiny">${esc0(m.src)} · ${r.w} words · ${fmt(r.s)}</span></summary>`+
    `<div class="mprob">${paras(m.q)}</div><div class="mcaption"><span>Your answer</span></div><div class="mmy">${esc0(r.t || "(blank)")}</div><div class="mmodel"><div class="mcaption"><span>Model answer</span></div><div class="mans">${m.a.map(p => `<p>${escL(p)}</p>`).join("")}</div></div></details>`;
}
function stats(rs){
  const g = k => rs.filter(r => r.g === k).length, w = rs.length ? Math.round(rs.reduce((a, r) => a + r.w, 0) / rs.length) : 0;
  return `<div class="mstats"><span><b>${rs.length}</b>answered</span><span><b>${g(2)}</b>got it</span><span><b>${g(1)}</b>partly</span><span><b>${g(0)}</b>missed</span><span><b>${w}</b>words on average</span></div>`;
}
function finish(){
  const rs = run.results; run = null; persist();
  $("mDoneH").textContent = "Sitting finished";
  $("mSum").innerHTML = stats(rs) + `<div class="msum">${rs.map(item).join("")}</div>`;
  show("done");
}
function history(){
  const rs = Object.entries(done).filter(([k]) => BYID[k]).map(([i, r]) => Object.assign({ i }, r)).sort((a, b) => b.d - a.d);
  $("mDoneH").textContent = "My past answers";
  $("mSum").innerHTML = stats(rs) + `<p class="tiny">Your latest answer to each problem, newest first. Answers are saved in this browser only.</p><div class="msum">${rs.map(item).join("")}</div>`;
  show("done");
}
$("mBack").onclick = () => show("setup");

/* ---- tab wiring ---- */
document.addEventListener("pfr:tab", e => {
  document.body.classList.toggle("mock", e.detail === "mock");
  if (e.detail === "mock") { if ($("mockTab").classList.contains("mode-mcq")) return; if ($("mRun").hidden && $("mDone").hidden) show("setup"); else if (!$("mRun").hidden && run && !run.revealed && !$("mRun").classList.contains("paused")) startClock(); }
  else if (tick) { stopClock(); persist(); if (run) { $("mRun").classList.add("paused"); $("mClock").classList.add("paused"); $("mPausedMsg").hidden = false; $("mText").style.visibility = "hidden"; $("mPause").setAttribute("aria-pressed", "true"); $("mPause").textContent = "Resume"; } }
});
document.addEventListener("visibilitychange", () => { if (document.hidden && tick) { $("mPause").click(); } });
renderSetup();
if (!$("mockTab").hidden) { document.body.classList.add("mock"); show("setup"); }
})();
