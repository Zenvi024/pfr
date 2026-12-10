// Reviewer textbook layout: chapter label, numbered headings, bold codal phrases, "What the cases say" holdings with the
// full case in the pop-up, "Cases in this part", Commentary folds, Try it panels, change boxes, old Civil Code folds.
const { chromium } = require("playwright");
const path = require("path");
const file = "file://" + path.resolve(__dirname, "../build/site.html");
let fails = 0; const ok = (c, m, x = "") => { console.log((c ? "ok - " : "not ok - ") + m, x); if (!c) fails++; };
(async () => {
  const b = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  for (const w of [400, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    const errs = []; p.on("pageerror", e => errs.push(e.message));
    await p.goto(file); await p.waitForTimeout(700);
    await p.evaluate(() => { setTab("rev"); openSec(SECS.findIndex(s => s.id === "void"), false); });
    await p.waitForTimeout(300);
    const s = await p.evaluate(() => {
      const sec = document.getElementById("void");
      return { chap: sec.querySelector(".chap")?.textContent, strip: document.querySelectorAll("#rcontent .ccases").length,
        jur: sec.querySelectorAll(".jur").length, jc: sec.querySelectorAll(".jc[id]").length, bank: sec.querySelectorAll(".casebank .casefull").length,
        bankHidden: sec.querySelector(".casebank")?.offsetParent === null, oldCards: document.querySelectorAll("#rcontent .case").length,
        further: sec.querySelectorAll(".further .caseref").length, h3: getComputedStyle(sec.querySelector("h3"), "::before").content,
        bold: sec.querySelectorAll(".codal b").length, refs: document.querySelectorAll("#rcontent .caseref").length,
        tries: document.querySelectorAll("#rcontent details.try").length, chg: document.querySelectorAll("#rcontent .chg").length,
        old: document.querySelectorAll("#rcontent details.oldcode").length };
    });
    ok(s.chap === "Chapter 6", `${w}: chapter label`, s.chap);
    ok(s.strip === 0 && s.oldCards === 0, `${w}: no case strip at the top, no case cards in the text`, `${s.strip}/${s.oldCards}`);
    ok(s.jur > 10 && s.jc >= 40 && s.bank >= s.jc && s.bankHidden, `${w}: holdings in the text, full cases in a hidden bank`, `${s.jur} blocks, ${s.jc} holdings, ${s.bank} cards`);
    ok(s.further > 10, `${w}: "Cases in this part" lines`, s.further);
    ok(/6/.test(s.h3) && /counter|1/.test(s.h3), `${w}: numbered heading`, s.h3);
    ok(s.bold > 20, `${w}: codal key phrases in bold`, s.bold);
    ok(s.refs > 600, `${w}: case names linked`, s.refs);
    ok(s.tries > 150 && s.chg >= 14 && s.old >= 10, `${w}: Try it panels, change boxes, old Civil Code folds`, `${s.tries}/${s.chg}/${s.old}`);
    // holding's case name opens the full case in the pop-up, facts folded behind a toggle
    const pop = await p.evaluate(() => {
      const r = [...document.querySelectorAll("#void .jc .cn")].find(x => { const c = document.getElementById(x.dataset.case); return c && c.querySelector(".cfacts"); });
      r.scrollIntoView({ block: "center" }); r.click();
      const cp = document.getElementById("cpop"), f = cp.querySelector(".cp-case .cfacts");
      return { open: !cp.hidden, case: !!cp.querySelector(".cp-case .cn"), factsHidden: f && getComputedStyle(f).display === "none", ff: !!cp.querySelector("[data-ff]") };
    });
    ok(pop.open && pop.case && pop.factsHidden && pop.ff, `${w}: case name opens the full case, facts folded`, JSON.stringify(pop));
    const shown = await p.evaluate(() => { document.querySelector("#cpop [data-ff]").click(); return getComputedStyle(document.querySelector("#cpop .cp-case .cfacts")).display !== "none"; });
    ok(shown, `${w}: Show facts opens them`);
    await p.evaluate(() => { document.querySelector("#cpop [data-ff]").click(); });
    const go = await p.evaluate(() => { const g = document.querySelector("#cpop [data-case-go]"); const id = g.dataset.caseGo; g.click(); const el = document.getElementById(id); const r = el.getBoundingClientRect(); return { closed: document.getElementById("cpop").hidden, vis: r.top > -5 && r.top < innerHeight, jc: el.classList.contains("jc") }; });
    ok(go.closed && go.vis && go.jc, `${w}: Open in reviewer jumps to the holding`, JSON.stringify(go));
    // Try it: answer hidden until asked
    const tr = await p.evaluate(() => { const d = document.querySelector("#void details.try"); d.open = true; d.scrollIntoView(); const a = d.querySelector(".ta"); const before = getComputedStyle(a).display; d.querySelector(".reveal").click(); return { before, after: getComputedStyle(a).display }; });
    ok(tr.before === "none" && tr.after !== "none", `${w}: Try it hides the answer until asked`, JSON.stringify(tr));
    // search finds a holding
    const gs = await p.evaluate(() => { GS = null; return gsIndex().cases.length; });
    ok(gs >= 400, `${w}: universal search indexes the holdings`, gs);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    ok(sw <= w, `${w}: no horizontal scroll`, sw);
    ok(!errs.length, `${w}: no page errors`, errs.join(" | "));
    await p.close();
  }
  await b.close();
  console.log(fails ? `FAIL (${fails})` : "OK"); process.exit(fails ? 1 : 0);
})();
