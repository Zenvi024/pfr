/* ---------- reviewer reading polish: textbook layout (holdings in the text, full cases in pop-ups), Try it panels ---------- */
{
const RC = $("rcontent");
// long ledes collapse to three lines
RC.querySelectorAll(".rv .lede").forEach(l => {
  if (l.textContent.length < 260) return;
  l.classList.add("clamp");
  const b = document.createElement("button"); b.className = "ledemore uichrome"; b.textContent = "Show the full scope";
  b.onclick = () => { const on = l.classList.toggle("clamp"); b.textContent = on ? "Show the full scope" : "Show less"; };
  l.after(b);
});
// "Try it" panels: the answer stays hidden until asked
RC.addEventListener("click", e => {
  const r = e.target.closest(".reveal"); if (r) { const d = r.closest("details.try"); d.classList.add("shown"); return; }
  const g = e.target.closest("[data-go-case]"); if (g) { e.preventDefault(); const el = document.getElementById(g.dataset.goCase); if (el) goTo(el); }
});
// case facts live in the pop-up, folded unless the reader chose to see them (remembered)
let FOLD = store.get("pfr_factsfold", true);
// opening a search hit inside a folded panel opens the panel
{ const g = goTo; goTo = function(el){ const d = el && el.closest && el.closest("details"); if (d) d.open = true; return g(el); }; }

// case names in italics anywhere in the reviewer open the case card in the pop-up
const norm = s => String(s).toLowerCase().replace(/\bcourt of appeals\b/g, "ca").replace(/\bintermediate appellate court\b/g, "iac").replace(/&/g, "and").replace(/[^a-z0-9ñ ]+/g, " ").replace(/\s+/g, " ").trim();
const IDX = new Map();
const add = (k, c) => { if (!k) return; if (!IDX.has(k)) IDX.set(k, []); IDX.get(k).push(c); };
RC.querySelectorAll(".casefull").forEach(c => { const cn = c.querySelector(".cn"); if (!cn) return; add(norm(cn.textContent), c); add(norm(c.dataset.ck || ""), c); });
// case citations in running text ("Navarro v. Domagtoy", "Republic v. CA and Castro") become case links
const W = String.raw`(?:\p{Lu}[\p{L}\p{N}'’.\-]*|de|del|dela|la|y|and|&|Jr\.|Sr\.|III|IV)`;
const CITE = new RegExp(String.raw`\p{Lu}[\p{L}\p{N}'’.\-]*(?:\s+${W}){0,6}\s+vs?\.\s+\p{Lu}[\p{L}\p{N}'’.\-]*(?:\s+${W}){0,6}`, "gu");
function matchCite(s, near){
  const [L, R] = s.split(/\s+vs?\.\s+/); if (!R) return null;
  const lw = L.split(/\s+/), rw = R.split(/\s+/);
  for (let i = 0; i < lw.length; i++) for (let j = rw.length; j > 0; j--) {
    const left = lw.slice(i).join(" "), right = rw.slice(0, j).join(" ");
    const l = IDX.get(norm(left + " v. " + right));
    if (l) return { card: l.find(c => c.closest("section") === near) || l[0], text: left + s.slice(L.length).match(/^\s+vs?\.\s+/)[0] + right };
  }
  return null;
}
const SKIPSEL = ".cn,.cchip,a,h2,h3,h4,.cref,.uichrome,button,.art,script,style,textarea";
{
  const tw = document.createTreeWalker(RC, NodeFilter.SHOW_TEXT, { acceptNode: n => / vs?\. /.test(n.nodeValue) && !n.parentElement.closest(SKIPSEL) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT });
  const nodes = []; while (tw.nextNode()) nodes.push(tw.currentNode);
  nodes.forEach(n => {
    const t = n.nodeValue, near = n.parentElement.closest("section"), own = n.parentElement.closest(".jc,.casefull");
    let out = null, last = 0, m; CITE.lastIndex = 0;
    while ((m = CITE.exec(t))) {
      const hit = matchCite(m[0], near); if (!hit || (own && (hit.card === own || hit.card.id === own.id + "-card"))) continue;
      const at = m.index + m[0].indexOf(hit.text);
      out = out || document.createDocumentFragment();
      out.append(t.slice(last, at));
      const sp = document.createElement("span"); sp.className = "caseref"; sp.dataset.case = hit.card.id; sp.setAttribute("role", "button"); sp.tabIndex = 0; sp.textContent = hit.text;
      out.append(sp); last = at + hit.text.length;
    }
    if (out) { out.append(t.slice(last)); n.replaceWith(out); }
  });
}
function openCasePop(card, ref){
  clearTimeout(cpT); if (cpRef && cpRef.setAttribute) cpRef.setAttribute("aria-expanded", "false");
  cpRef = ref; cpPinned = true;
  const c = card.cloneNode(true); c.removeAttribute("id"); c.className = "case"; c.querySelectorAll(".cfbtn,.uichrome").forEach(b => b.remove());
  const cf = c.querySelector(".cfacts");
  if (cf) { const fb = document.createElement("button"); fb.type = "button"; fb.className = "cp-ff"; fb.dataset.ff = "1"; cf.before(fb); c.classList.toggle("ffold", FOLD); }
  c.querySelectorAll("[id]").forEach(x => x.removeAttribute("id")); c.querySelectorAll(".bl").forEach(x => x.classList.remove("bl"));
  const sec = card.closest("section.rv");
  CP.innerHTML = `<div class="cp-head"><span class="cp-t">Case${sec ? " · " + esc0(sec.dataset.short || "") : ""}</span><button class="ghost" id="cpX" aria-label="Close">Close <kbd>Esc</kbd></button></div><div class="cp-body"><div class="cp-art cp-case" data-key="">${c.outerHTML}<div class="cp-foot"><button class="ghost" data-case-go="${card.id.replace(/-card$/, "")}">Open in reviewer</button></div></div></div>`;
  CP.hidden = false; CP.classList.remove("sheet", "center"); CP.style.transform = ""; placePop();
}
const caseClick = e => {
  const r = e.target.closest(".caseref");
  if (r && !r.closest(".bl:not(.shown)")) { e.preventDefault(); e.stopPropagation(); const c = document.getElementById(r.dataset.case); if (c) { if (cpRef === r && cpPinned && !CP.hidden) closePop(); else openCasePop(c, r); } return; }
  const ff = e.target.closest("#cpop [data-ff]");
  if (ff) { e.preventDefault(); e.stopPropagation(); const c = ff.closest(".case"); FOLD = !c.classList.toggle("ffold"); store.set("pfr_factsfold", FOLD); return; }
  const g = e.target.closest("#cpop [data-case-go]");
  if (g) { const el = document.getElementById(g.dataset.caseGo); closePop(); closeOvl(); closeGS && closeGS(); setTab("rev"); goTo(el); }
};
document.addEventListener("click", caseClick, true);
document.addEventListener("keydown", e => { const r = e.target.closest && e.target.closest(".caseref"); if (r && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); caseClick({ target: r, preventDefault(){}, stopPropagation(){} }); } }, true);
}
/* the colour key sits behind a button in the tools row instead of taking a row of its own */
{
  const lg = document.querySelector("#rmain .legend"), row = document.querySelector("#rmain .rtools");
  if (lg && row) {
    const b = document.createElement("button"); b.className = "ghost"; b.id = "legendBtn"; b.title = "What the box colours mean";
    const set = on => { lg.hidden = !on; b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "Colour key ▾" : "Colour key"; store.set("pfr_legend", on); };
    b.onclick = () => set(lg.hidden); row.append(b); set(store.get("pfr_legend", false));
  }
}

/* Quiz traps: one item at a time. Tap the item or ›, swipe, or use ← → when the box has focus; "Show all" lists them. */
(function(){
  const cur = a => +(a.dataset.i || 0);
  function show(a, j){
    const it = a.querySelectorAll(".qt-i"), k = it.length; j = ((j % k) + k) % k;
    it.forEach((x, i) => x.classList.toggle("on", i === j));
    a.querySelectorAll(".qt-dots i").forEach((x, i) => x.classList.toggle("on", i === j));
    const n = a.querySelector(".qt-n"); if (n) n.textContent = (j + 1) + " / " + k;
    a.dataset.i = j;
  }
  window.qtShow = show;
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest(".qt.multi"); if (!a) return;
    if (e.target.closest(".qt-p")) return show(a, cur(a) - 1);
    if (e.target.closest(".qt-x")) return show(a, cur(a) + 1);
    const all = e.target.closest(".qt-all");
    if (all) { const on = a.classList.toggle("all"); all.textContent = on ? "One at a time" : "Show all"; return; }
    if (a.classList.contains("all") || Date.now() - (a._sw || 0) < 400) return;
    if (e.target.closest("a,button,.cref,.caseref,.xref,mark")) return;
    const sel = getSelection(); if (sel && String(sel).trim()) return;
    const d = e.target.closest(".qt-dots i");
    if (d) return show(a, [...d.parentNode.children].indexOf(d));
    if (e.target.closest(".qt-list")) show(a, cur(a) + 1);
  });
  document.addEventListener("keydown", e => {
    const a = document.activeElement;
    if (!a || !a.classList || !a.classList.contains("qt") || a.classList.contains("all")) return;
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") { show(a, cur(a) + (e.key === "ArrowRight" ? 1 : -1)); e.preventDefault(); e.stopPropagation(); }
  }, true);
  let sx = 0, sy = 0, box = null;
  document.addEventListener("pointerdown", e => { box = e.target.closest && e.target.closest(".qt.multi:not(.all) .qt-list") ? e.target.closest(".qt") : null; sx = e.clientX; sy = e.clientY; });
  document.addEventListener("pointerup", e => {
    if (!box) return; const dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) { show(box, cur(box) + (dx < 0 ? 1 : -1)); box._sw = Date.now(); }
    box = null;
  });
  // search results and links that land on a hidden item bring it to the front
  const g = goTo; goTo = function(el){
    const li = el && el.closest && el.closest(".qt-i"), a = li && li.closest(".qt.multi");
    if (a && !a.classList.contains("all")) show(a, [...li.parentNode.children].indexOf(li));
    return g(el);
  };
})();
