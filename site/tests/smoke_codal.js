// Article pop-ups, quiz keyboard + focus mode, universal search (400 px light, 1280 px dark).
const {chromium}=require('playwright');
const path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM||undefined}).catch(()=>chromium.launch());
let bad=0;const ok=(c,m)=>{console.log((c?'ok':'FAIL')+' - '+m);if(!c)bad++};
for(const [w,scheme] of [[400,'light'],[1280,'dark']]){
  const p=await b.newPage({viewport:{width:w,height:900},colorScheme:scheme});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.goto('file://'+path.resolve(process.argv[2]||'build/site.html'));
  await p.evaluate(()=>{localStorage.clear()});await p.reload();
  // quiz: keys
  await p.click('[data-p=mid]');await p.selectOption('#nq','20');await p.click('#startBtn');
  await p.keyboard.press('1');
  ok(await p.isVisible('#qfeedback'),`${w}: key 1 answers`);
  const n1=await p.textContent('#qnum');await p.keyboard.press('Enter');const n2=await p.textContent('#qnum');
  ok(n1!==n2&&/Item 2/.test(n2),`${w}: Enter goes to next (${n2})`);
  await p.keyboard.press('b');ok(await p.isVisible('#qfeedback'),`${w}: key B answers`);
  await p.keyboard.press('ArrowLeft');ok(/Item 1/.test(await p.textContent('#qnum')),`${w}: ← goes back`);
  await p.keyboard.press('f');ok(await p.evaluate(()=>getComputedStyle(document.getElementById('top')).display==='none'),`${w}: F hides the header (focus mode)`);
  await p.keyboard.press('Escape');ok(await p.evaluate(()=>getComputedStyle(document.getElementById('top')).display!=='none'),`${w}: Esc leaves focus mode`);
  await p.keyboard.press('?');ok(await p.isVisible('#ovl'),`${w}: ? shows shortcuts`);await p.keyboard.press('Escape');ok(!(await p.isVisible('#ovl')),`${w}: Esc closes it`);
  // pop-up in a quiz explanation: find an item whose explanation cites an article
  let found=false;
  for(let i=0;i<25&&!found;i++){
    if(!(await p.isVisible('#qfeedback')))await p.keyboard.press('1');
    if(await p.$('#qfeedback .cref >> visible=true')){found=true;break}
    await p.keyboard.press('Enter');if(await p.isVisible('#results'))break;
  }
  if(found){await p.click('#qfeedback .cref >> visible=true');ok(await p.isVisible('#cpop .cp-txt p'),`${w}: explanation article opens pop-up: ${(await p.textContent('#cpop .cp-lab')).slice(0,40)}`);
    const pb=await p.evaluate(()=>{const r=document.getElementById('cpop').getBoundingClientRect();return [r.left,r.right]});ok(pb[0]>=0&&pb[1]<=w+1,`${w}: pop-up inside viewport ${pb}`);
    await p.keyboard.press('Escape');ok(!(await p.isVisible('#cpop')),`${w}: Esc closes pop-up`);}
  else ok(false,`${w}: found a cited article in explanations`);
  // reviewer pop-up + next article
  await p.click('#tabRev');
  const r=await p.$('#rcontent section.rv:not([hidden]) .cref');ok(!!r,`${w}: reviewer has article links`);
  if(r){await r.scrollIntoViewIfNeeded();await r.click();ok(await p.isVisible('#cpop .cp-txt'),`${w}: reviewer pop-up opens`);
    const l1=await p.textContent('#cpop .cp-lab');const nx=await p.$('#cpop [data-go]');if(nx){await nx.click();const l2=await p.textContent('#cpop .cp-lab');ok(l1!==l2,`${w}: ‹ › steps articles (${l2.slice(0,30)})`)}
    await p.keyboard.press('Escape');}
  // universal search
  await p.keyboard.press('/');ok(await p.evaluate(()=>document.activeElement.id==='gsq'),`${w}: / focuses search`);
  await p.keyboard.type('Art. 36');await p.waitForTimeout(400);
  const first=await p.textContent('#gsres .gs-r small');ok(/Art\. 36/.test(first),`${w}: "Art. 36" puts the provision first (${first})`);
  await p.keyboard.press('Enter');ok(await p.isVisible('#cpop .cp-txt'),`${w}: Enter opens the provision`);await p.keyboard.press('Escape');
  await p.fill('#gsq','psychological incapacity');await p.waitForTimeout(400);
  const groups=await p.$$eval('#gsres .gs-g span',x=>x.map(e=>e.textContent));ok(groups.length>=3,`${w}: grouped results ${groups.join(' | ')}`);
  const qi=await p.$('#gsres .gs-r[data-h]:below(:text("Quiz items"))');
  const qb=await p.$$eval('#gsres .gs-g',(gs)=>{const g=gs.find(x=>/Quiz items/.test(x.textContent));return g?g.nextElementSibling.dataset.h:null});
  if(qb!==null){await p.click(`#gsres [data-h="${qb}"]`);ok(await p.isVisible('#ovl .anslist'),`${w}: quiz result opens with its answer`);await p.keyboard.press('Escape')}
  await p.fill('#gsq','Cantor');await p.waitForTimeout(400);
  const cb=await p.$$eval('#gsres .gs-g',(gs)=>{const g=gs.find(x=>/Cases/.test(x.textContent));return g?g.nextElementSibling.dataset.h:null});
  ok(cb!==null,`${w}: case search finds Cantor`);
  if(cb!==null){await p.click(`#gsres [data-h="${cb}"]`);await p.waitForTimeout(300);ok(await p.isVisible('#revTab')&&!!(await p.$('.flash')),`${w}: case result jumps into the reviewer`)}
  // context resolution: the same bare "Art. N" goes to the right Code
  const ctx=await p.evaluate(()=>{const get=(re)=>[...document.querySelectorAll('.cref')].filter(e=>re.test((e.closest('li,p,td')||e.parentNode).textContent)&&/^Arts?\.? ?21$/.test(e.textContent.trim())).map(e=>e.dataset.k);
    const w=get(/Wassmer/);const all=[...document.querySelectorAll('.cref')];
    const voidNull=all.filter(e=>/void under\s*$/.test((e.previousSibling||{}).textContent||'')&&e.textContent.trim()==='Art. 36').map(e=>e.dataset.k);
    const foreign=all.filter(e=>/German Code\s*$/.test((e.previousSibling||{}).textContent||'')).length;
    return {w,voidNull,foreign}});
  ok(ctx.w.length>0&&ctx.w.every(k=>k==='NCC 21'),`${w}: Wassmer "Art. 21" opens Civil Code Art. 21 (${[...new Set(ctx.w)]})`);
  ok(ctx.voidNull.length>0&&ctx.voidNull.every(k=>k==='FC 36'),`${w}: "void under Art. 36" opens FC 36 (${[...new Set(ctx.voidNull)]})`);
  ok(ctx.foreign===0,`${w}: foreign-code articles stay unlinked`);
  await p.screenshot({path:`build/codal_${w}.png`});
  const sw=await p.evaluate(()=>document.documentElement.scrollWidth);ok(sw<=w,`${w}: no horizontal scroll (${sw})`);
  ok(!errs.length,`${w}: no page errors ${errs.join('; ')}`);
  await p.close();
}
await b.close();console.log(bad?`${bad} FAILED`:'OK');process.exit(bad?1:0)})();
