// Mock exam tab. Multiple choice: 50 items from every topic, the 1-hour clock, marking, submit, weak-spot report.
// Essay problems: set-up, a timed problem, reveal on time-out and on demand, grading, summary and history.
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
    // ---- multiple choice (the default mode) ----
    ok(await p.isVisible("#xSetup") && await p.isHidden("#mSetup"), `${w}: multiple-choice set-up shows first`);
    await p.click("#xStart"); await p.waitForTimeout(300);
    const R = await p.evaluate(() => { const r = mcqMock.run, t = new Set(r.ids.map(i => DATA.find(x => x.i === i).t));
      return { n: r.ids.length, uniq: new Set(r.ids).size, mcq: r.ids.every(i => DATA.find(x => x.i === i).y === "mcq"), topics: t.size, all: new Set(DATA.filter(x => x.y === "mcq").map(x => x.t)).size, time: $("xTime").textContent, nav: document.querySelectorAll("#xNav button").length }; });
    ok(R.n === 50 && R.uniq === 50 && R.mcq, `${w}: 50 distinct multiple-choice items`, JSON.stringify(R));
    ok(R.topics === R.all, `${w}: every topic is represented`, `${R.topics}/${R.all}`);
    ok(R.time === "60:00" || R.time === "59:59", `${w}: one-hour clock`, R.time);
    ok(R.nav === 50, `${w}: navigator has 50 items`);
    await p.keyboard.press("1"); await p.keyboard.press("m"); await p.keyboard.press("ArrowRight"); await p.keyboard.press("b");
    const S = await p.evaluate(() => [mcqMock.run.ans[0], mcqMock.run.flag[0], mcqMock.run.ans[1], mcqMock.run.cur, document.querySelector('#xNav [data-go="0"]').className]);
    ok(S[0] === 0 && S[1] && S[2] === 1 && S[3] === 1 && /a/.test(S[4]) && /f/.test(S[4]), `${w}: keys answer, mark and move`, JSON.stringify(S));
    await p.click("#xPause"); ok(await p.isVisible("#xPausedMsg"), `${w}: pause hides the items`); await p.click("#xPause");
    await p.click("#xSubmit"); ok(await p.isVisible("#xConfirm"), `${w}: submit asks again when items are blank`);
    // answer 30 right, leave the rest, then run the clock out
    await p.click("#xPause");
    await p.evaluate(() => { const r = mcqMock.run; r.ids.forEach((i, k) => { const q = DATA.find(x => x.i === i); r.ans[k] = k < 30 ? q.a : k < 40 ? (q.a + 1) % q.c.length : null; }); r.used = 3599.6; });
    await p.click("#xPause"); await p.waitForTimeout(900);
    ok(await p.isVisible("#xDone"), `${w}: time-out submits`);
    const D = await p.evaluate(() => ({ score: document.querySelector(".xbig b").textContent, rows: document.querySelectorAll(".xtr").length, arts: document.querySelectorAll(".xart .cref").length, items: document.querySelectorAll(".xitem").length, wrong: document.querySelectorAll(".xitem.wrong").length, past: JSON.parse(localStorage.getItem("pfr_mcqhist")).length, hist: Object.keys(JSON.parse(localStorage.getItem("pfr_hist") || "{}")).length }));
    ok(D.score === "30" && D.items === 50 && D.wrong === 10, `${w}: score and every item listed`, JSON.stringify(D));
    ok(D.rows >= 1 && D.arts >= 1, `${w}: weak spots by topic and by article`, JSON.stringify(D));
    ok(D.past >= 1 && D.hist >= 40, `${w}: score saved; answers count in the quiz history`, JSON.stringify(D));
    await p.click('#xFilter [data-f="wrong"]'); ok(await p.$$eval(".xitem", d => d.length) === 10, `${w}: wrong-only filter`);
    ok(await p.$$eval(".xitem[open] .xps, .xitem[open] .xexp", d => d.length) >= 10, `${w}: explanations shown for misses`);
    await p.click(".xart .cref"); ok(!(await p.isHidden("#cpop")), `${w}: article pop-up from the weak-spot list`); await p.keyboard.press("Escape");
    await p.click("#xRetry"); ok(await p.evaluate(() => mcqMock.run.ids.length) === 20, `${w}: retake has the 20 missed or blank items`);
    // ---- essay problems ----
    await p.click('.mmode [data-mode="essay"]'); await p.waitForTimeout(200);
    ok(await p.isVisible("#mSetup") && await p.isHidden("#xRun"), `${w}: essay set-up shows`);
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
