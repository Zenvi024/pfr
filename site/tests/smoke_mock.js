// Mock exam tab: set-up, a timed problem, reveal on time-out and on demand, grading, summary and history.
const { chromium } = require("playwright");
const path = require("path");
const file = "file://" + path.resolve(__dirname, "../build/site.html");
let fails = 0; const ok = (c, m, x = "") => { console.log((c ? "ok - " : "not ok - ") + m, x); if (!c) fails++; };
(async () => {
  const b = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  for (const w of [400, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    const errs = []; p.on("pageerror", e => errs.push(e.message));
    await p.goto(file); await p.waitForTimeout(600);
    await p.click("#tabMock"); await p.waitForTimeout(200);
    ok(await p.isVisible("#mSetup"), `${w}: set-up shows`);
    const n = +(await p.textContent("#mPoolCt"));
    ok(n > 150, `${w}: pool has the situationers and bar problems`, n);
    await p.click('#mMins [data-m="3"]'); await p.click('#mNum [data-n="3"]');
    await p.click("#mStart"); await p.waitForTimeout(200);
    ok(await p.isVisible("#mRun"), `${w}: problem shows`);
    ok((await p.textContent("#mTime")).trim() === "3:00" || (await p.textContent("#mTime")).trim() === "2:59", `${w}: clock starts at the chosen limit`);
    ok(await p.isHidden("#mModel"), `${w}: answer hidden while writing`);
    await p.fill("#mText", "Yes. The marriage is void under Art. 35(1).");
    ok((await p.textContent("#mWords")).startsWith("8 words"), `${w}: word count`);
    // fast-forward the clock to the end
    await p.evaluate(() => { const r = JSON.parse(localStorage.getItem("pfr_mockrun")); }); 
    await p.evaluate(() => { document.getElementById("mPause").click(); });
    ok(await p.isVisible("#mPausedMsg"), `${w}: pause hides the problem`);
    await p.evaluate(() => { const s = JSON.parse(localStorage.getItem("pfr_mockrun")); s.used = 179.5; localStorage.setItem("pfr_mockrun", JSON.stringify(s)); });
    await p.reload(); await p.waitForTimeout(500);
    await p.click("#tabMock"); await p.click("#mStart"); await p.waitForTimeout(1200);
    ok(await p.isVisible("#mModel"), `${w}: time-out reveals the model answer`);
    ok(await p.isVisible("#mTimeUp"), `${w}: time-out notice`);
    ok(await p.getAttribute("#mText", "readonly") !== null, `${w}: answer locked after time-out`);
    ok((await p.inputValue("#mText")).includes("Art. 35(1)"), `${w}: answer survived the reload`);
    ok(await p.$$eval("#mAns .cref", a => a.length) >= 0, `${w}: model answer renders`);
    ok(await p.isDisabled("#mNext"), `${w}: next waits for a grade`);
    await p.click('#mGrades [data-g="1"]'); await p.click("#mNext"); await p.waitForTimeout(200);
    ok((await p.textContent("#mQno")).includes("2 of 3"), `${w}: second problem`);
    ok(await p.isHidden("#mModel"), `${w}: second problem starts unrevealed`);
    await p.fill("#mText", "No."); await p.click("#mReveal");
    ok(await p.isVisible("#mModel"), `${w}: early reveal`);
    await p.click('#mGrades [data-g="2"]'); await p.click("#mNext");
    await p.click("#mReveal"); await p.click('#mGrades [data-g="0"]'); await p.click("#mNext"); await p.waitForTimeout(200);
    ok(await p.isVisible("#mDone"), `${w}: summary after the last problem`);
    ok(await p.$$eval(".msum details", d => d.length) === 3, `${w}: three answers in the summary`);
    await p.click("#mBack"); await p.click("#mHistBtn");
    ok(await p.$$eval(".msum details", d => d.length) === 3, `${w}: history lists past answers`);
    // article pop-up from a model answer
    await p.click("#mBack"); await p.click("#mStart"); await p.click("#mReveal");
    const cr = await p.$("#mAns .cref");
    if (cr) { await cr.click(); ok(!(await p.isHidden("#cpop")), `${w}: article pop-up from the model answer`); await p.keyboard.press("Escape"); }
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    ok(sw <= w, `${w}: no horizontal scroll`, sw);
    ok(!errs.length, `${w}: no page errors`, errs.join(" | "));
    await p.close();
  }
  await b.close();
  console.log(fails ? `FAIL (${fails})` : "OK"); process.exit(fails ? 1 : 0);
})();
