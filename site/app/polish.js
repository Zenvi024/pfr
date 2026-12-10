/* ---------- reviewer reading polish: chapter strip, folded case facts, case-name pop-ups ---------- */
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
// case facts: fold behind a button (holding first); the toolbar switch shows all facts
RC.querySelectorAll(".case .cfacts").forEach(f => {
  const b = document.createElement("button"); b.className = "cfbtn uichrome"; b.type = "button"; b.textContent = "Facts"; b.setAttribute("aria-expanded", "false");
  f.before(b);
});
RC.addEventListener("click", e => {
  const b = e.target.closest(".cfbtn"); if (b) { const c = b.closest(".case"); const on = c.classList.toggle("open"); b.setAttribute("aria-expanded", on); return; }
  const g = e.target.closest("[data-go-case]"); if (g) { e.preventDefault(); const el = document.getElementById(g.dataset.goCase); if (el) goTo(el); }
});
let FOLD = store.get("pfr_factsfold", true);
const fb = document.createElement("button"); fb.className = "ghost"; fb.id = "factsBtn"; fb.title = "Show every case's facts, or only the holdings (each card keeps its own Facts button)";
const setFold = on => { FOLD = on; store.set("pfr_factsfold", on); RC.classList.toggle("factsfold", on); fb.setAttribute("aria-pressed", String(!on)); fb.textContent = on ? "Case facts: folded" : "Case facts: shown"; };
fb.onclick = () => setFold(!FOLD);
$("blurBtn").after(fb); setFold(FOLD);
// opening a search hit or a chip inside folded facts unfolds that card
{ const g = goTo; goTo = function(el){ const c = el && el.closest && el.closest(".case"); if (c) c.classList.add("open"); const d = el && el.closest && el.closest("details"); if (d) d.open = true; return g(el); }; }

// case names in italics anywhere in the reviewer open the case card in the pop-up
const norm = s => String(s).toLowerCase().replace(/\bcourt of appeals\b/g, "ca").replace(/\bintermediate appellate court\b/g, "iac").replace(/&/g, "and").replace(/[^a-z0-9ñ ]+/g, " ").replace(/\s+/g, " ").trim();
const IDX = new Map();
const add = (k, c) => { if (!k) return; if (!IDX.has(k)) IDX.set(k, []); IDX.get(k).push(c); };
RC.querySelectorAll(".case").forEach(c => { const cn = c.querySelector(".cn"); if (!cn) return; add(norm(cn.textContent), c); add(norm(c.dataset.ck || ""), c); });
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
    const t = n.nodeValue, near = n.parentElement.closest("section"), own = n.parentElement.closest(".case");
    let out = null, last = 0, m; CITE.lastIndex = 0;
    while ((m = CITE.exec(t))) {
      const hit = matchCite(m[0], near); if (!hit || hit.card === own) continue;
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
  const c = card.cloneNode(true); c.removeAttribute("id"); c.classList.add("open"); c.querySelectorAll(".cfbtn,.uichrome").forEach(b => b.remove());
  c.querySelectorAll("[id]").forEach(x => x.removeAttribute("id")); c.querySelectorAll(".bl").forEach(x => x.classList.remove("bl"));
  const sec = card.closest("section.rv");
  CP.innerHTML = `<div class="cp-head"><span class="cp-t">Case${sec ? " · " + esc0(sec.dataset.short || "") : ""}</span><button class="ghost" id="cpX" aria-label="Close">Close <kbd>Esc</kbd></button></div><div class="cp-body"><div class="cp-art cp-case" data-key="">${c.outerHTML}<div class="cp-foot"><button class="ghost" data-case-go="${card.id}">Open in reviewer</button></div></div></div>`;
  CP.hidden = false; CP.classList.remove("sheet", "center"); CP.style.transform = ""; placePop();
}
const caseClick = e => {
  const r = e.target.closest(".caseref");
  if (r && !r.closest(".bl:not(.shown)")) { e.preventDefault(); e.stopPropagation(); const c = document.getElementById(r.dataset.case); if (c) { if (cpRef === r && cpPinned && !CP.hidden) closePop(); else openCasePop(c, r); } return; }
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
