// Reviewer polish: chapter strip, folded case facts, case-name pop-ups, numbered headings, bold codal phrases.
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
      return { chap: sec.querySelector(".chap")?.textContent, chips: sec.querySelectorAll(".cchip").length, cards: sec.querySelectorAll(".case").length,
        h3: getComputedStyle(sec.querySelector("h3"), "::before").content, bold: sec.querySelectorAll(".codal b").length,
        folded: [...sec.querySelectorAll(".case .cfacts")].filter(f => f.offsetParent === null).length, facts: sec.querySelectorAll(".case .cfacts").length,
        refs: document.querySelectorAll("#rcontent .caseref").length };
    });
    ok(s.chap === "Chapter 6", `${w}: chapter label`, s.chap);
    ok(s.chips > 30 && s.chips <= s.cards, `${w}: one chip per case`, `${s.chips}/${s.cards}`);
    ok(/6/.test(s.h3) && /counter|1/.test(s.h3), `${w}: numbered heading`, s.h3);
    ok(s.bold > 20, `${w}: codal key phrases in bold`, s.bold);
    ok(s.facts > 20 && s.folded === s.facts, `${w}: case facts folded by default`, `${s.folded}/${s.facts}`);
    ok(s.refs > 250, `${w}: case citations linked`, s.refs);
    // open one card's facts
    const opened = await p.evaluate(() => { const b = document.querySelector("#void .case .cfbtn"); b.click(); return b.closest(".case").querySelector(".cfacts").offsetParent !== null; });
    ok(opened, `${w}: a card's Facts button opens its facts`);
    // chip jumps to card
    await p.evaluate(() => { const d = document.querySelector("#void details.ccases"); d.open = true; });
    const jumped = await p.evaluate(() => { const c = document.querySelectorAll("#void .cchip")[5]; c.click(); const el = document.getElementById(c.dataset.goCase); const r = el.getBoundingClientRect(); return r.top >= -5 && r.top < innerHeight; });
    ok(jumped, `${w}: chip scrolls to its case`);
    // case pop-up
    const pop = await p.evaluate(() => { const r = [...document.querySelectorAll("#void .caseref")].find(x => x.offsetParent); r.scrollIntoView({ block: "center" }); r.click();
      const cp = document.getElementById("cpop"); return { open: !cp.hidden, case: !!cp.querySelector(".cp-case .cn"), facts: !!cp.querySelector(".cp-case .cfacts") }; });
    ok(pop.open && pop.case, `${w}: case name opens the case card`, JSON.stringify(pop));
    const art = await p.evaluate(() => { const c = document.querySelector("#cpop .cref"); if (!c) return "none"; c.click(); return document.querySelectorAll("#cpop .cp-art").length; });
    ok(art === "none" || art >= 2, `${w}: article cited in a case pop-up opens below`, art);
    const go = await p.evaluate(() => { const g = document.querySelector("#cpop [data-case-go]"); const id = g.dataset.caseGo; g.click(); return { closed: document.getElementById("cpop").hidden, id }; });
    ok(go.closed, `${w}: Open in reviewer closes the pop-up`);
    // global switch
    await p.click("#factsBtn");
    const all = await p.evaluate(() => [...document.querySelectorAll("#void .case .cfacts")].every(f => getComputedStyle(f).display !== "none"));
    ok(all, `${w}: Case facts switch shows every card's facts`);
    await p.click("#factsBtn");
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    ok(sw <= w, `${w}: no horizontal scroll`, sw);
    ok(!errs.length, `${w}: no page errors`, errs.join(" | "));
    await p.close();
  }
  await b.close();
  console.log(fails ? `FAIL (${fails})` : "OK"); process.exit(fails ? 1 : 0);
})();
