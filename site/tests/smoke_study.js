// Study tools: quiz trap cards, summary tables, the finals codal sheet, reading settings, highlighter + notes, NCC vs FC comparison, summary sheets.
// NODE_PATH=$(npm root -g) CHROMIUM=/opt/pw-browsers/chromium node tests/smoke_study.js
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../build/site.html');
const TOPN=25;let bad=0;const ok=(c,m)=>{console.log((c?'ok':'FAIL')+' - '+m);if(!c)bad++};
(async()=>{const b=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{});
for(const [w,scheme] of [[400,'light'],[1280,'dark']]){
  const ctx=await b.newContext({viewport:{width:w,height:860},colorScheme:scheme});const p=await ctx.newPage();
  const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.goto(URL);await p.click('#tabRev');
  // quiz traps: short tap-through cards (statement + verdict + one-line reason)
  const tr=await p.evaluate(()=>({tp:document.querySelectorAll('#rcontent .note.trap.tp').length,all:document.querySelectorAll('#rcontent .note.trap').length,qt:document.querySelectorAll('#rcontent .note.trap.qt').length,
    items:document.querySelectorAll('#rcontent .qt-i').length,noV:[...document.querySelectorAll('#rcontent .qt-i')].filter(li=>!li.querySelector('.qv')).length,
    oneOn:[...document.querySelectorAll('#rcontent .qt.multi')].every(a=>a.querySelectorAll('.qt-i.on').length===1)}));
  ok(tr.tp===0&&tr.qt===tr.all&&tr.qt>=150&&tr.items>=450&&tr.noV===0&&tr.oneOn,`${w}: quiz traps are cards ${JSON.stringify(tr)}`);
  const qc=await p.evaluate(()=>{setTab('rev');const a=document.querySelector('#rcontent .qt.multi');a.id='QTT';goTo(a);a.scrollIntoView({block:'center'});return a.dataset.n});
  await p.click('#QTT .qt-list');const q1=await p.textContent('#QTT .qt-n');
  await p.click('#QTT .qt-p');const q2=await p.textContent('#QTT .qt-n');
  await p.focus('#QTT');await p.keyboard.press('ArrowRight');await p.keyboard.press('ArrowRight');const q3=await p.textContent('#QTT .qt-n');
  await p.click('#QTT .qt-all');const vis=await p.evaluate(()=>[...document.querySelectorAll('#QTT .qt-i')].filter(li=>getComputedStyle(li).visibility==='visible'&&li.offsetHeight>0).length);
  await p.click('#QTT .qt-all');
  const gt=await p.evaluate(()=>{const a=document.getElementById('QTT');const li=a.querySelectorAll('.qt-i')[1];goTo(li);return li.classList.contains('on')});
  ok(q1===`2 / ${qc}`&&q2===`1 / ${qc}`&&q3===`3 / ${qc}`&&vis===+qc&&gt,`${w}: tap, arrows, keys, Show all and goTo move through traps (${q1}, ${q2}, ${q3}, all=${vis}/${qc}, goTo=${gt})`);
  // Tolentino notes: header, lead, numbered lists, his-view tags; text kept
  const tn=await p.evaluate(()=>{const C=[...document.querySelectorAll('#rcontent details.comm')].filter(d=>/^Commentary \(Tolentino\)/.test(d.querySelector('summary').textContent));return {n:C.length,closed:C.filter(d=>!d.open).length,left:document.querySelectorAll('#rcontent aside.note.tol:not(.key)').length,key:document.querySelectorAll('#rcontent aside.note.tol.tn.key .tl-h').length,stray:[...document.querySelectorAll('#rcontent li')].filter(l=>!l.closest('aside,details,table,.case')&&/^\s*Tolentino\b/.test(l.textContent)).length,ol:document.querySelectorAll('#rcontent .commb ol.tl-enum').length,view:document.querySelectorAll('#rcontent .commb .tl-view').length,
    ex:(()=>{const el=C.find(n=>n.textContent.includes('valid where celebrated is valid everywhere'));return el&&el.querySelectorAll('ol.tl-enum>li').length})(),
    tlclash:document.querySelector('#rcontent .commb .tl-tag')&&getComputedStyle(document.querySelector('#rcontent .commb .tl-tag')).display}});
  const en=await p.evaluate(()=>({n:document.querySelectorAll('#rcontent .enl').length,inCodal:document.querySelectorAll('#rcontent .codal .enl, #rcontent .chg .enl').length,bg:(()=>{const e=document.querySelector('#rcontent .enl');return e&&getComputedStyle(e).backgroundColor})()}));
  ok(en.n>=200&&en.inCodal===0&&en.bg==='rgb(123, 30, 43)',`${w}: maroon shorthand tags on enumerations, none inside verbatim provisions ${JSON.stringify(en)}`);
  ok(tn.n>=215&&tn.closed===tn.n&&tn.left===0&&tn.key>=15&&tn.stray===0&&tn.ol>=40&&tn.view>=15&&tn.ex===2&&tn.tlclash==='inline-block',`${w}: Tolentino notes folded into closed Commentary lines (key ones open as cards), structure kept ${JSON.stringify(tn)}`);
  const tv=await p.evaluate(()=>[...document.querySelectorAll('#rcontent .commb .tl-tag')].filter(x=>!x.closest('.tl-ex')).map(x=>{const s=getComputedStyle(x);return s.backgroundColor+'|'+s.color}));
  ok(tv.length>=15&&tv.every(c=>!c.startsWith('rgba(0, 0, 0, 0)')&&c.split('|')[0]!==c.split('|')[1]),`${w}: "His view" tags have a visible background (${tv[0]})`);
  const cl=await p.evaluate(()=>{const C=[...document.querySelectorAll('#rcontent .note.warn')];return {n:C.length,clar:C.filter(c=>c.classList.contains('clar')&&c.querySelector('.clar-t')).length,
    bg:getComputedStyle(C[0]).backgroundColor,fs:parseFloat(getComputedStyle(C[0]).fontSize)<parseFloat(getComputedStyle(document.querySelector('#rcontent p')).fontSize)}});
  ok(cl.n>=110&&cl.clar===cl.n&&cl.bg==='rgba(0, 0, 0, 0)'&&cl.fs,`${w}: clarification notes are quiet title-and-bullet notes ${JSON.stringify(cl)}`);
  const un=await p.evaluate(()=>({n:document.querySelectorAll('#rcontent .note.uribe.tn').length,all:document.querySelectorAll('#rcontent .note.uribe').length,k:document.querySelectorAll('#rcontent .note.uribe .tl-k').length,
    qa:(()=>{const el=[...document.querySelectorAll('#rcontent .note.uribe')].find(n=>n.textContent.includes('De Borja variations'));return el?[...el.querySelectorAll('.tl-k')].map(x=>x.textContent).join('|'):''})()}));
  ok(un.n>=170&&un.k>=40&&/PROBLEM|Problem/.test(un.qa)&&/Answer/i.test(un.qa),`${w}: professor notes restructured ${JSON.stringify(un)}`);
  // written problems moved out of the reviewer; sorters are one-card decks
  ok(await p.evaluate(()=>document.querySelectorAll('#rcontent .ex').length===0&&document.querySelectorAll('#rcontent .sorter.deck').length>=30),`${w}: no Q&A boxes left in the reviewer; sorters are decks`);
  const dk2=await p.evaluate(()=>{const S=document.querySelector('#rcontent .sorter');const v=S.closest('section.rv');openSec(SECS.indexOf(v),false);
    const vis=()=>[...S.querySelectorAll('.sit')].filter(x=>x.offsetParent).length;const a=vis();S.querySelector('.sit.cur .sbtn button').click();S.querySelector('.sit.cur [data-next]').click();
    return {a,b:vis(),cur:[...S.querySelectorAll('.sit')].findIndex(x=>x.classList.contains('cur'))}});
  ok(dk2.a===1&&dk2.b===1&&dk2.cur===1,`${w}: sorter shows one card and Next moves on ${JSON.stringify(dk2)}`);
  await p.click('#tabQuiz');await p.click('#probsBtn');
  const pb=await p.evaluate(()=>({n:document.querySelectorAll('#pbBody .ex').length,hid:getComputedStyle(document.querySelector('#pbBody .ex .a')).display}));
  await p.click('#pbBody .pb-show');ok(pb.n>0&&pb.hid==='none'&&await p.evaluate(()=>getComputedStyle(document.querySelector('#pbBody .ex .a')).display==='block'),`${w}: Written problems in the Quiz tab, answers hidden until shown (${pb.n})`);
  await p.keyboard.press('Escape');await p.click('#tabRev');
  // reading settings
  await p.click('#rdBtn');ok(await p.isVisible('#rdPanel'),`${w}: Aa opens reading settings`);
  const fs0=await p.evaluate(()=>parseFloat(getComputedStyle(document.documentElement).fontSize));
  await p.click('#rdPanel [data-rd="size"][data-v="1"]');await p.click('#rdPanel [data-rd="size"][data-v="1"]');
  const fs1=await p.evaluate(()=>parseFloat(getComputedStyle(document.documentElement).fontSize));ok(fs1>fs0,`${w}: A+ enlarges text ${fs0}→${fs1}`);
  await p.click('[data-set="measure"] [data-v="60"]');await p.click('[data-set="lh"] [data-v="1.32"]');await p.click('#rdFonts [data-f="dys"]');await p.click('[data-set="theme"] [data-v="sepia"]');
  const rd=await p.evaluate(()=>{const rv=document.querySelector('section.rv:not([hidden])');const cs=getComputedStyle(rv);return {mw:parseFloat(cs.maxWidth),lh:parseFloat(cs.lineHeight)/parseFloat(cs.fontSize),body:getComputedStyle(document.body).fontFamily,theme:document.documentElement.dataset.theme,bg:getComputedStyle(document.body).backgroundColor}});
  ok(rd.lh>2.1&&/OpenDyslexic/.test(rd.body)&&rd.theme==='sepia',`${w}: spacing ${rd.lh.toFixed(2)}, font ${rd.body.slice(0,14)}, theme ${rd.theme} (${rd.bg})`);
  await p.waitForTimeout(300);ok(await p.evaluate(()=>document.fonts.check('16px OpenDyslexic')),`${w}: OpenDyslexic loads from fonts/`);
  await p.reload();await p.click('#tabRev');ok(await p.evaluate(()=>document.documentElement.dataset.theme==='sepia'),`${w}: reading settings persist`);
  await p.click('#rdBtn');await p.click('#rdReset');await p.keyboard.press('Escape');ok(!(await p.isVisible('#rdPanel'))&&await p.evaluate(()=>!document.documentElement.dataset.theme),`${w}: reset + Esc`);
  // floating Aa dock + focus / blur modes
  await p.evaluate(()=>window.scrollTo(0,2000));const dk=await p.evaluate(()=>{const r=document.getElementById('rdBtn').getBoundingClientRect();return {b:innerHeight-r.bottom,rt:innerWidth-r.right,pos:getComputedStyle(document.getElementById('rdDock')).position}});
  ok(dk.pos==='fixed'&&dk.b>=12&&dk.b<=24&&dk.rt>=12&&dk.rt<=24,`${w}: Aa floats bottom right while scrolled (${dk.b}, ${dk.rt})`);
  await p.click('#rdBtn');await p.click('#mdFocus');
  ok(await p.evaluate(()=>document.body.classList.contains('reading')&&getComputedStyle(document.getElementById('top')).display==='none'&&getComputedStyle(document.getElementById('rside')).display==='none'),`${w}: Focus mode switch hides header + sidebar`);
  await p.click('#mdBlur');ok(await p.evaluate(()=>BLUR&&document.getElementById('rcontent').classList.contains('blurmode')&&document.getElementById('blurBtn').getAttribute('aria-pressed')==='true'&&document.getElementById('rdBtn').classList.contains('m-b')),`${w}: Blur switch turns blur mode on (synced with the sticky button)`);
  await p.keyboard.press('Escape');await p.keyboard.press('Escape');ok(await p.evaluate(()=>!document.body.classList.contains('reading')&&document.getElementById('rdPanel').hidden),`${w}: Esc closes the panel, then leaves focus mode`);
  await p.keyboard.press('f');ok(await p.evaluate(()=>document.body.classList.contains('reading')),`${w}: F toggles focus mode in the reviewer`);
  await p.click('#dockExit');await p.keyboard.press('b');ok(await p.evaluate(()=>!document.body.classList.contains('reading')&&!BLUR),`${w}: exit pill + B toggles blur off`);
  // highlight + note
  const i=await p.evaluate(()=>SECS.findIndex(s=>s.id==='rights'));await p.evaluate(i=>openSec(i,false),i);
  await p.evaluate(()=>{const el=[...document.querySelectorAll('section#rights p')].find(x=>!x.classList.contains('lede')&&x.firstChild&&x.firstChild.nodeType===3);el.scrollIntoView({block:'center'});const r=document.createRange();r.setStart(el.firstChild,0);r.setEnd(el.firstChild,30);getSelection().removeAllRanges();getSelection().addRange(r)});
  await p.waitForTimeout(450);ok(await p.isVisible('#hlbar'),`${w}: selecting text shows the highlighter`);
  await p.click('#hlbar [data-note]');ok(await p.isVisible('#hledit'),`${w}: Note opens the editor`);
  await p.fill('#heNote','zebra mnemonic for Title III');await p.click('#heX');
  const hl=await p.evaluate(()=>({m:document.querySelectorAll('mark.hl').length,n:document.querySelectorAll('mark.hl.nlast').length,ct:document.getElementById('notesCt').textContent}));
  ok(hl.m>=1&&hl.n===1&&hl.ct==='1',`${w}: highlight painted with note marker ${JSON.stringify(hl)}`);
  await p.reload();await p.click('#tabRev');ok(await p.evaluate(()=>document.querySelectorAll('mark.hl.nlast').length===1),`${w}: highlight survives reload`);
  // highlighter keys: 1-4 colour the selection, then 1-4 recolour / Delete removes the open highlight
  await p.evaluate(()=>{const el=[...document.querySelectorAll('section#rights p')].filter(x=>!x.classList.contains('lede')&&x.firstChild&&x.firstChild.nodeType===3&&x.firstChild.nodeValue.length>40&&!x.querySelector('mark'))[2];el.scrollIntoView({block:'center'});const r=document.createRange();r.setStart(el.firstChild,0);r.setEnd(el.firstChild,25);getSelection().removeAllRanges();getSelection().addRange(r)});
  await p.waitForTimeout(400);await p.keyboard.press('3');
  ok(await p.evaluate(()=>HL.length===2&&HL[1].c==='b'&&document.querySelectorAll('mark.hl-b').length>=1&&getSelection().isCollapsed),`${w}: key 3 highlights the selection blue`);
  await p.evaluate(()=>openEdit(HL[1],false));await p.keyboard.press('1');ok(await p.evaluate(()=>HL[1].c==='y'),`${w}: key 1 recolours the open highlight`);
  await p.keyboard.press('Delete');ok(await p.evaluate(()=>HL.length===1&&document.getElementById('hledit').hidden),`${w}: Delete removes it`);
  await p.keyboard.press('2');ok(await p.evaluate(()=>HL.length===1),`${w}: number keys do nothing without a selection`);
  await p.click('#gsq');await p.keyboard.type('zebra mnemonic');await p.waitForTimeout(400);
  const g=await p.$$eval('#gsres .gs-g span',x=>x.map(e=>e.textContent));ok(g.some(x=>/My highlights/.test(x)),`${w}: universal search finds notes (${g})`);
  await p.keyboard.press('Enter');await p.waitForTimeout(300);ok(await p.evaluate(()=>document.querySelector('mark.hl.act')!==null),`${w}: search result jumps to the highlight`);
  await p.click('#notesBtn');ok(await p.isVisible('#ntList .nt-i'),`${w}: My notes lists it`);
  await p.fill('#ntQ','nothing-like-this');ok(!(await p.isVisible('#ntList .nt-i')),`${w}: notes filter`);await p.fill('#ntQ','');
  await p.click('#ntList [data-del]');ok(await p.evaluate(()=>!document.querySelector('mark.hl')&&JSON.parse(localStorage.getItem('pfr_hl')).length===0),`${w}: delete removes it`);await p.keyboard.press('Escape');
  // NCC vs FC
  const cb=await p.$('section#rights .cmpbtn');await cb.scrollIntoViewIfNeeded();await cb.click();
  const cmp=await p.evaluate(()=>{const c=document.querySelector('section#rights .cmp');return c&&{ins:[...c.querySelectorAll('ins')].map(x=>x.textContent),head:c.querySelector('.cmp-h b').textContent}});
  ok(cmp&&cmp.ins.some(x=>/love/.test(x)),`${w}: FC 68 vs NCC 109 marks "love" as added (${cmp&&cmp.head})`);
  await p.click('#cmpBtn');const nc=await p.$$eval('.cmp-ovl .cmp',x=>x.length);ok(nc>=10,`${w}: section comparison lists ${nc} articles`);await p.keyboard.press('Escape');
  await p.evaluate(()=>openPop(['FC 69'],null,true));await p.click('#cpop [data-pcmp]');ok(await p.isVisible('#cpop .cmp'),`${w}: pop-up compare`);await p.keyboard.press('Escape');
  ok(await p.evaluate(()=>Object.keys(SRCOF).length)>150,`${w}: FC articles with a Civil Code source`);
  // summary sheets
  await p.click('#sheetBtn');ok(await p.isVisible('#sheetView .sheet'),`${w}: summary sheet opens`);
  const fit=await p.textContent('#svFit');ok(/one page/.test(fit),`${w}: ${fit.slice(0,90)}`);
  const pages=await p.evaluate(()=>SECS.map(s=>prepSheets([s.id],'8.5in 13in',true,'one')[0]).filter(r=>r.pages>1).map(r=>r.id));ok(!pages.length,`${w}: every topic fits one long-bond page ${pages}`);
  const sw2=await p.evaluate(()=>document.querySelector('#sheetView').scrollWidth);ok(sw2<=w,`${w}: sheet viewer fits the width (${sw2})`);
  await p.screenshot({path:`build/study_sheet_${w}.png`});await p.keyboard.press('Escape');ok(!(await p.isVisible('#sheetView')),`${w}: Esc closes the sheet`);
  // quiz reading aids
  await p.click('#tabQuiz');
  await p.evaluate(()=>startQuiz([DATA.find(x=>x.i==="R-104"),DATA.find(x=>x.i==="X-53"),DATA.find(x=>x.y==="tf")]));
  ok(await p.textContent('#qcall')==='Was the marriage of Roderick and Faye valid?',`${w}: the question is pulled out first`);
  ok(!(await p.textContent('#qstem')).includes('Was the marriage of Roderick'),`${w}: and not repeated in the facts`);
  const fx=await p.evaluate(()=>({r:[...new Set([...document.querySelectorAll('#qstem .fx-nm')].filter(x=>x.textContent==='Roderick').map(x=>x.className))],f:document.querySelector('#qstem .fx-nm.fx-n1')?.textContent,n:[...document.querySelectorAll('#qstem .fx-num')].map(x=>x.textContent)}));
  ok(fx.r.length===1&&fx.f==='Faye'&&['18','16 years','25 years','5 years'].every(x=>fx.n.includes(x)),`${w}: names keep one colour each and numbers are marked (${fx.n})`);
  await p.keyboard.press('h');ok(await p.evaluate(()=>document.body.classList.contains('nofx')),`${w}: H turns the colours off`);await p.keyboard.press('h');
  await p.keyboard.press('Shift+Digit1');await p.keyboard.press('Shift+KeyB');
  ok(await p.evaluate(()=>[...document.querySelectorAll('#qchoices .struck')].map(x=>x.dataset.i).join()==='0,1'&&ans[cur]===null),`${w}: Shift+1 and Shift+B cross out without answering`);
  await p.keyboard.press('1');ok(await p.evaluate(()=>ans[cur]===null&&!document.querySelector('#qchoices [data-i="0"]').classList.contains('struck')),`${w}: picking a crossed-out choice un-crosses it first`);
  await p.click('#qchoices [data-i="1"]');ok(await p.evaluate(()=>ans[cur]===null&&!document.querySelector('#qchoices [data-i="1"]').classList.contains('struck')),`${w}: so does clicking one`);
  await p.click('#qchoices [data-i="0"]',{button:'right'});ok(await p.evaluate(()=>document.querySelector('#qchoices [data-i="0"]').classList.contains('struck')),`${w}: right-click crosses out`);
  await p.keyboard.press('3');ok(await p.evaluate(()=>ans[cur]===2&&document.querySelector('#qchoices [data-i="0"]').classList.contains('struck')),`${w}: answering keeps the strikes`);
  const split=await p.evaluate(()=>{const a=document.querySelector('.qfacts').getBoundingClientRect(),c=document.querySelector('.qans').getBoundingClientRect();return c.left>a.right-1});
  ok(split===(w>=1000),`${w}: two columns only on wide screens (${split})`);
  await p.click('#nextBtn');ok(await p.evaluate(()=>!document.querySelector('#qchoices .struck')),`${w}: strikes are per item`);
  await p.click('#prevBtn');ok(await p.evaluate(()=>document.querySelector('#qchoices [data-i="0"]').classList.contains('struck')),`${w}: and come back with it`);
  await p.click('#nextBtn');await p.click('#nextBtn');ok(await p.evaluate(()=>$("qcall").hidden),`${w}: no pulled-out question on a true-or-false item`);
  // summary tables (adapted from Rj's reviewer) after the topics they sum up
  const st=await p.evaluate(()=>{const f=[...document.querySelectorAll('#rcontent figure.sumtab')];return {n:f.length,cap:f.every(x=>x.querySelector('figcaption .sumtab-k')&&x.querySelector('tbody tr')),
    head:f.every(x=>x.querySelector('thead th')),src:f.every(x=>/Rj/.test(x.querySelector('.sumtab-src').textContent))}});
  ok(st.n>=14&&st.cap&&st.head&&st.src,`${w}: summary tables ${JSON.stringify(st)}`);
  // finals codal sheet: every topic, verbatim provisions, fits five long-bond pages at 7 pt or more
  await p.evaluate(()=>{setTab('rev')});await p.click('#provBtn');await p.waitForTimeout(200);
  const ps=await p.evaluate(()=>{const b=$("pvBody");const f=prepProv('8.5in 13in',true);return {open:!$("provView").hidden,t:b.querySelectorAll('.ps-t').length,a:b.querySelectorAll('.ps-a').length,
    marks:/\(\d+a\)|\(n\)\s*$/m.test(b.textContent),k:b.querySelectorAll('.ps-k.cref').length,f,fit:$("pvFit").textContent,
    hl:b.querySelectorAll('.ps-b mark.ps-hl').length,enl:b.querySelectorAll('.ps-i .enl').length,star:b.querySelectorAll('.ps-a.key .ps-star').length,en:b.querySelectorAll('.ps-en').length,loose:b.querySelectorAll('.ps-a>.ps-i').length,num:b.querySelectorAll('.ps-en .ps-i>.ps-m:first-child').length===b.querySelectorAll('.ps-en .ps-i').length}});
  ok(ps.open&&ps.t===TOPN&&ps.a>=150&&ps.k===ps.a&&!ps.marks,`${w}: codal sheet covers every topic ${JSON.stringify(ps)}`);
  ok(ps.hl>=200&&ps.star>=40&&ps.en>=40&&!ps.loose&&ps.num&&ps.enl>=180,`${w}: codal sheet highlights key words, stars key articles and boxes every enumeration`);
  ok(ps.f.pages<=5&&ps.f.pt>=7,`${w}: codal sheet prints on at most 5 pages at 7 pt or more ${JSON.stringify(ps.f)}`);
  await p.click('#pvBody .ps-k');ok(!(await p.isHidden('#cpop')),`${w}: an article tag opens the full text`);await p.keyboard.press('Escape');
  await p.selectOption('#pvJump','adopt');ok(await p.evaluate(()=>{const r=$("pvBody").querySelector('.ps-t[data-t="adopt"]').getBoundingClientRect(),q=$("pvBody").getBoundingClientRect();return Math.abs(r.top-q.top)<40}),`${w}: jump to a topic`);
  await p.keyboard.press('Escape');ok(await p.isHidden('#provView'),`${w}: Esc closes the codal sheet`);
  const sw=await p.evaluate(()=>document.documentElement.scrollWidth);ok(sw<=w,`${w}: no horizontal scroll (${sw})`);
  ok(!errs.length,`${w}: no page errors ${errs.join('; ')}`);
  await ctx.close();
}
await b.close();console.log(bad?`${bad} FAILED`:'OK');process.exit(bad?1:0)})();
