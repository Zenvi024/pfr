/* ===================== study tools (app/study.js) =====================
   1. Reading settings: text size, line width, line spacing, letter spacing, font, theme (saved per device)
   2. Highlighter + notes: select reviewer text -> colour or note; stored as text offsets per section, searchable
   3. NCC vs FC: word-level comparison of each Family Code article with the Civil Code article(s) it came from
   4. Summary sheets: one compact page per topic (built by app/onepager.py), fitted to the paper and printed
   Elements with class "uichrome" are tool UI: they are skipped by highlight offsets, blur mode and search. */

/* ---------- 1. reading settings ---------- */
const RD_DEF={size:100,measure:74,lh:1,ls:0,font:"default",theme:"auto"};
let RD=Object.assign({},RD_DEF,store.get("pfr_read",{}));
const FONTS=[
  {id:"default",name:"Default",note:"Caslon + Plex"},
  {id:"plex",name:"IBM Plex Sans",note:"clean sans",fam:'"IBM Plex Sans",system-ui,sans-serif'},
  {id:"literata",name:"Literata",note:"book serif",fam:'"Literata",Georgia,serif',g:"Literata:ital,opsz,wght@0,7..72,400;0,7..72,700;1,7..72,400"},
  {id:"merri",name:"Merriweather",note:"sturdy serif",fam:'"Merriweather",Georgia,serif',g:"Merriweather:ital,wght@0,400;0,700;1,400"},
  {id:"source",name:"Source Serif 4",note:"crisp serif",fam:'"Source Serif 4",Georgia,serif',g:"Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,700;1,8..60,400"},
  {id:"atkinson",name:"Atkinson Hyperlegible",note:"low-vision legibility",fam:'"Atkinson Hyperlegible",system-ui,sans-serif',g:"Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400"},
  {id:"lexend",name:"Lexend",note:"reading fluency",fam:'"Lexend",system-ui,sans-serif',g:"Lexend:wght@400;700"},
  {id:"dys",name:"OpenDyslexic",note:"dyslexia-friendly",fam:'"OpenDyslexic",system-ui,sans-serif'},
  {id:"system",name:"System",note:"your device's font",fam:'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'}];
const fontLoaded=new Set();
function loadFonts(list){
  const need=list.filter(f=>f.g&&!fontLoaded.has(f.id));if(!need.length)return;
  need.forEach(f=>fontLoaded.add(f.id));
  const l=document.createElement("link");l.rel="stylesheet";
  l.href="https://fonts.googleapis.com/css2?"+need.map(f=>"family="+f.g).join("&")+"&display=swap";document.head.appendChild(l);
}
function applyRD(){
  const r=document.documentElement, st=r.style;
  st.setProperty("--rs",RD.size/100); st.setProperty("--measure",RD.measure?RD.measure+"ch":"none");
  st.setProperty("--lhm",RD.lh); st.setProperty("--ls",RD.ls+"em");
  document.body.classList.toggle("rd-wide",!RD.measure||RD.measure>80);
  const f=FONTS.find(x=>x.id===RD.font)||FONTS[0];
  if(f.fam){loadFonts([f]);st.setProperty("--body",f.fam);st.setProperty("--display",f.fam)}else{st.removeProperty("--body");st.removeProperty("--display")}
  if(RD.theme==="auto")r.removeAttribute("data-theme");else r.setAttribute("data-theme",RD.theme);
  store.set("pfr_read",RD);
  const p=$("rdPanel");if(p.hidden)return;
  $("rdSize").value=RD.size;$("rdSizeV").textContent=RD.size+"%";
  p.querySelectorAll(".seg").forEach(s=>s.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(RD[s.dataset.set])===b.dataset.v||(s.dataset.set!=="theme"&&+RD[s.dataset.set]===+b.dataset.v))));
  $("rdFonts").querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.f===RD.font));
}
(function initRD(){
  $("rdFonts").innerHTML=FONTS.map(f=>`<button type="button" data-f="${f.id}" style="${f.fam?`font-family:${esc0(f.fam)}`:""}"><span>${esc0(f.name)}</span><small>${esc0(f.note)}</small></button>`).join("");
  $("rdBtn").onclick=e=>{e.stopPropagation();toggleRD()};
  $("rdX").onclick=()=>toggleRD(false);
  $("rdReset").onclick=()=>{RD=Object.assign({},RD_DEF);applyRD()};
  $("rdSize").oninput=()=>{RD.size=+$("rdSize").value;applyRD()};
  $("rdPanel").addEventListener("click",e=>{
    const s=e.target.closest("[data-rd]");if(s){RD.size=Math.min(150,Math.max(85,RD.size+5*+s.dataset.v));applyRD();return}
    const b=e.target.closest(".seg button");if(b){const k=b.parentElement.dataset.set;RD[k]=k==="theme"?b.dataset.v:+b.dataset.v;applyRD();return}
    const f=e.target.closest("[data-f]");if(f){RD.font=f.dataset.f;applyRD()}});
  document.addEventListener("click",e=>{if(!$("rdPanel").hidden&&!e.target.closest("#rdPanel,#rdDock"))toggleRD(false)});
  applyRD();
})();
function toggleRD(on){
  const p=$("rdPanel");on=on===undefined?p.hidden:on;p.hidden=!on;$("rdBtn").setAttribute("aria-expanded",on);
  if(on){loadFonts(FONTS);applyRD();syncModes();p.querySelector(".mode:not(:disabled),.seg button[aria-pressed=true]").focus({preventScroll:true})}
}

/* ---------- 1b. modes: focus (reading) mode and blur mode, from the floating Aa panel or F / B ---------- */
const HLKEY={"1":"y","2":"g","3":"b","4":"p"};
const tabNow=()=>!$("revTab").hidden?"rev":!$("quizTab").hidden?"quiz":"other";
let READING=store.get("pfr_reading",false);
// keep the paragraph you are reading at the same height on screen when the layout around it changes
function keepPlace(fn){
  let el=null,top=0;
  if(tabNow()==="rev"){
    const r=$("rmain").getBoundingClientRect(),y=Math.max($("rstick").getBoundingClientRect().bottom+12,Math.min(innerHeight/3,240));
    for(const x of [r.left+40,r.left+r.width/3]){el=document.elementsFromPoint(x,y).find(n=>n.closest&&n.closest("#rcontent")&&n.id!=="rcontent");if(el)break}
    if(el)top=el.getBoundingClientRect().top}
  fn();
  if(el&&el.isConnected)window.scrollBy(0,el.getBoundingClientRect().top-top);
}
function setReading(on){
  READING=on;store.set("pfr_reading",on);
  keepPlace(()=>document.body.classList.toggle("reading",on));
  hideBar();syncModes();if(typeof spy==="function")spy();
}
function setBlur(on){BLUR=on;store.set("pfr_blur",on);applyBlur()}
function syncModes(){
  const t=tabNow(),f=t==="rev"?READING:document.body.classList.contains("focus");
  const mf=$("mdFocus"),mb=$("mdBlur");
  mf.setAttribute("aria-checked",f);mf.disabled=t==="other";
  $("mdFocusS").textContent=t==="quiz"?"Only the question card while a quiz runs":t==="rev"?"Only the text: hides the header, sidebar and tools":"Available in the reviewer and the quiz";
  mb.setAttribute("aria-checked",BLUR);mb.disabled=t!=="rev";
  $("mdBlurS").textContent=t==="rev"?"Hides key terms, case names and numbers; tap one to recall it":"Reviewer only: hides key terms, case names and numbers";
  const d=$("rdBtn");d.classList.toggle("m-f",t==="rev"&&READING||t==="quiz"&&f);d.classList.toggle("m-b",t==="rev"&&BLUR);
  d.setAttribute("aria-label","Reading settings"+(t==="rev"&&READING?", focus mode on":"")+(t==="rev"&&BLUR?", blur mode on":""));
}
$("mdFocus").onclick=()=>{tabNow()==="rev"?setReading(!READING):setFocus(!document.body.classList.contains("focus"))};
$("mdBlur").onclick=()=>setBlur(!BLUR);
$("dockExit").onclick=()=>setReading(false);
{const a=applyBlur;applyBlur=function(){a();syncModes()}}
{const f=setFocus;setFocus=function(on){f(on);syncModes()}}
{const t=setTab;setTab=function(x){t(x);syncModes()}}
document.body.classList.toggle("reading",READING);
document.addEventListener("keydown",e=>{
  if(e.ctrlKey||e.metaKey||e.altKey)return;
  const t=e.target,tag=t.tagName;
  if(tag==="INPUT"||tag==="TEXTAREA"||tag==="SELECT"||t.isContentEditable)return;
  if(tabNow()!=="rev"||!$("ovl").hidden||!$("sheetView").hidden||!$("provView").hidden)return;
  const k=e.key.toLowerCase(),c=HLKEY[e.key];
  // highlighter: 1-4 colour the selected text, N highlights it and opens a note; with a highlight open, 1-4 recolour it and Delete removes it
  if(!e.repeat&&(c||k==="n"||e.key==="Delete"||e.key==="Backspace")){
    if(edH&&!ED.hidden){
      if(c){e.preventDefault();ED.querySelector(`.sw[data-c="${c}"]`).click();return}
      if(e.key==="Delete"||e.key==="Backspace"){e.preventDefault();$("heDel").click();return}
    }else if((c||k==="n")&&selRange()){
      e.preventDefault();if(c)addHL(c);else{const h=addHL("y");if(h)openEdit(h,true)}return}
  }
  if(e.key==="/"&&READING)setReading(false);   // let the search box show; the global handler then focuses it
  else if(e.repeat)return;
  else if(k==="f"){e.preventDefault();setReading(!READING)}
  else if(k==="b"){e.preventDefault();setBlur(!BLUR)}
},true);

/* ---------- 2. highlighter + notes ---------- */
const HLCOL={y:"#ffd84d",g:"#7ee0a1",b:"#8fc3ff",p:"#ff9cc7"}, HLNAME={y:"Yellow",g:"Green",b:"Blue",p:"Pink"};
let HL=store.get("pfr_hl",[]);
function saveHL(){store.set("pfr_hl",HL);updTools()}
const SKIP_HL=".uichrome,.viz,script,style";
function textModel(sec){
  const nodes=[];let text="";
  const tw=document.createTreeWalker(sec,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(SKIP_HL)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  while(tw.nextNode()){const n=tw.currentNode;nodes.push([n,text.length]);text+=n.nodeValue}
  return {text,nodes};
}
function posIn(m,node,off){
  if(node.nodeType===3){const x=m.nodes.find(z=>z[0]===node);if(x)return x[1]+off}
  const ref=node.nodeType===3?node:(node.childNodes[off]||null);
  // first model node at/after ref (or after node's end when off is past the last child)
  for(const [n,s] of m.nodes){
    if(ref){if(ref===n||ref.contains(n)||(ref.compareDocumentPosition(n)&Node.DOCUMENT_POSITION_FOLLOWING))return s}
    else if(node.compareDocumentPosition(n)&Node.DOCUMENT_POSITION_FOLLOWING&&!node.contains(n))return s}
  return m.text.length;
}
function locate(h,m){
  const T=m.text;if(T.slice(h.s,h.e)===h.q)return [h.s,h.e];
  let best=-1,bs=-1e9,i=T.indexOf(h.q);
  while(i>=0){let sc=0;const pre=T.slice(Math.max(0,i-h.pre.length),i),suf=T.slice(i+h.q.length,i+h.q.length+h.suf.length);
    for(let k=1;k<=pre.length&&pre[pre.length-k]===h.pre[h.pre.length-k];k++)sc++;
    for(let k=0;k<suf.length&&suf[k]===h.suf[k];k++)sc++;
    sc-=Math.abs(i-h.s)/1e6;if(sc>bs){bs=sc;best=i}i=T.indexOf(h.q,i+1)}
  return best<0?null:[best,best+h.q.length];
}
const NOWRAP=/^(TABLE|TBODY|THEAD|TFOOT|TR|UL|OL|DL|COLGROUP)$/;
function paint(h,m){
  const at=locate(h,m);if(!at){h.lost=1;return false}
  delete h.lost;const [s,e]=at;let last=null;
  for(const [node,ns] of m.nodes){
    const len=node.nodeValue.length;if(ns+len<=s)continue;if(ns>=e)break;
    const a=Math.max(s,ns)-ns,b=Math.min(e,ns+len)-ns;if(a>=b)continue;
    if(!node.nodeValue.slice(a,b).trim()||NOWRAP.test(node.parentNode.nodeName))continue;
    let t=node;if(b<len)t.splitText(b);if(a>0)t=t.splitText(a);
    const mk=document.createElement("mark");mk.className=`hl hl-${h.c}`;mk.dataset.hid=h.id;t.replaceWith(mk);mk.appendChild(t);last=mk;
  }
  if(last){last.classList.toggle("nlast",!!h.n);if(h.n)last.title=h.n}
  return !!last;
}
function paintSection(sec){
  const hs=HL.filter(h=>h.sec===sec.id).sort((a,b)=>b.s-a.s);if(!hs.length)return;
  let m=textModel(sec),floor=Infinity;
  hs.forEach(h=>{if(h.e>floor)m=textModel(sec);paint(h,m);floor=Math.min(floor,h.s)});
}
function unpaint(id){
  document.querySelectorAll(`mark.hl[data-hid="${id}"]`).forEach(mk=>{const p=mk.parentNode;mk.replaceWith(...mk.childNodes);p.normalize()});
}
function marksOf(id){return [...document.querySelectorAll(`mark.hl[data-hid="${id}"]`)]}
function restyle(h){const ms=marksOf(h.id);ms.forEach(mk=>{mk.className=`hl hl-${h.c}`;mk.removeAttribute("title")});const l=ms[ms.length-1];if(l){l.classList.toggle("nlast",!!h.n);if(h.n)l.title=h.n}}
function selRange(){
  const s=getSelection();if(!s||s.isCollapsed||!s.rangeCount)return null;
  const r=s.getRangeAt(0),anc=r.commonAncestorContainer.nodeType===3?r.commonAncestorContainer.parentElement:r.commonAncestorContainer;
  const sec=anc.closest&&anc.closest("#rcontent section.rv");
  if(!sec||anc.closest(".uichrome,.viz,input,textarea,button"))return null;
  if(r.toString().trim().length<2)return null;
  return {r,sec};
}
function addHL(c){
  const x=selRange();if(!x)return null;const {r,sec}=x,m=textModel(sec);
  let s=posIn(m,r.startContainer,r.startOffset),e=posIn(m,r.endContainer,r.endOffset);
  while(s<e&&/\s/.test(m.text[s]))s++;while(e>s&&/\s/.test(m.text[e-1]))e--;
  if(e-s<2)return null;
  const h={id:Date.now().toString(36)+Math.random().toString(36).slice(2,6),sec:sec.id,s,e,q:m.text.slice(s,e),pre:m.text.slice(Math.max(0,s-40),s),suf:m.text.slice(e,e+40),c,n:"",t:Date.now()};
  HL.push(h);getSelection().removeAllRanges();hideBar();paint(h,m);saveHL();
  const ms=marksOf(h.id);ms.forEach(x=>x.classList.add("fresh"));setTimeout(()=>ms.forEach(x=>x.classList.remove("fresh")),700);
  return h;
}
const BAR=$("hlbar"), COARSE=matchMedia("(pointer:coarse)");
function hideBar(){BAR.hidden=true}
let barT=0;
function showBar(){
  clearTimeout(barT);barT=setTimeout(()=>{
    const x=selRange();if(!x||$("revTab").hidden){hideBar();return}
    const rects=[...x.r.getClientRects()].filter(q=>q.width>0);const f=rects[0]||x.r.getBoundingClientRect(),l=rects[rects.length-1]||f;
    BAR.hidden=false;const w=BAR.offsetWidth,hgt=BAR.offsetHeight;
    let top=COARSE.matches?l.bottom+12:f.top-hgt-10;if(top<8)top=l.bottom+10;if(top+hgt>innerHeight-8)top=Math.max(8,f.top-hgt-10);
    const cx=COARSE.matches?(l.left+l.right)/2:(f.left+f.right)/2;
    BAR.style.left=Math.min(Math.max(8,cx-w/2),innerWidth-w-8)+"px";BAR.style.top=top+"px";
  },COARSE.matches?260:120);
}
document.addEventListener("selectionchange",()=>{const s=getSelection();if(!s||s.isCollapsed){clearTimeout(barT);barT=setTimeout(()=>{const z=getSelection();if(!z||z.isCollapsed)hideBar()},150);return}showBar()});
addEventListener("scroll",()=>{if(!BAR.hidden)showBar()},{passive:true});
BAR.addEventListener("pointerdown",e=>e.preventDefault());
BAR.addEventListener("mousedown",e=>e.preventDefault());
BAR.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
  if(b.dataset.note){const h=addHL("y");if(h)openEdit(h,true)}else addHL(b.dataset.c)});
/* editor */
const ED=$("hledit");let edH=null,edT=0;
function openEdit(h,focus){
  edH=h;const ms=marksOf(h.id);if(!ms.length)return;
  document.querySelectorAll("mark.hl.act").forEach(x=>x.classList.remove("act"));ms.forEach(x=>x.classList.add("act"));
  ED.hidden=false;$("heNote").value=h.n||"";
  ED.querySelectorAll(".sw").forEach(b=>b.setAttribute("aria-pressed",b.dataset.c===h.c));
  const r=ms[ms.length-1].getBoundingClientRect(),w=ED.offsetWidth;
  ED.style.left=(Math.min(Math.max(8,r.left),innerWidth-w-8)+scrollX)+"px";ED.style.top=(r.bottom+8+scrollY)+"px";
  if(focus)$("heNote").focus({preventScroll:true});
}
function closeEdit(){if(!edH)return;ED.hidden=true;document.querySelectorAll("mark.hl.act").forEach(x=>x.classList.remove("act"));edH=null}
$("heNote").addEventListener("input",()=>{if(!edH)return;edH.n=$("heNote").value.trim();clearTimeout(edT);edT=setTimeout(()=>{saveHL();restyle(edH||{id:""})},300)});
ED.addEventListener("click",e=>{const b=e.target.closest("button");if(!b||!edH)return;
  if(b.dataset.c){edH.c=b.dataset.c;restyle(edH);saveHL();ED.querySelectorAll(".sw").forEach(x=>x.setAttribute("aria-pressed",x===b))}
  else if(b.id==="heDel"){unpaint(edH.id);HL=HL.filter(x=>x!==edH);saveHL();closeEdit()}
  else if(b.id==="heX"){saveHL();restyle(edH);closeEdit()}});
document.addEventListener("click",e=>{
  if(e.target.closest("#hledit,#hlbar"))return;
  const mk=e.target.closest("mark.hl");
  if(mk&&!e.target.closest(".cref")&&getSelection().isCollapsed){const h=HL.find(x=>x.id===mk.dataset.hid);if(h){openEdit(h);return}}
  if(edH){saveHL();closeEdit()}});
/* notes list (overlay) */
let ntFilter={q:"",c:{y:1,g:1,b:1,p:1}};
function secShort(id){const s=document.getElementById(id);return s?s.dataset.short:id}
function noteItems(){const order=Object.fromEntries(SECS.map((s,i)=>[s.id,i]));return HL.slice().sort((a,b)=>(order[a.sec]??99)-(order[b.sec]??99)||a.s-b.s)}
function renderNotes(){
  const q=ntFilter.q.toLowerCase().split(/\s+/).filter(Boolean);
  const list=noteItems().filter(h=>ntFilter.c[h.c]&&q.every(w=>(h.q+" "+h.n).toLowerCase().includes(w)));
  let html="",last=null;
  list.forEach(h=>{if(h.sec!==last){html+=`<div class="nt-g">${esc0(secShort(h.sec))}</div>`;last=h.sec}
    html+=`<div class="nt-i" style="--c:${HLCOL[h.c]}"><q>${esc0(h.q.length>260?h.q.slice(0,260)+"…":h.q)}</q>${h.n?`<div class="nt-n">${esc0(h.n)}</div>`:""}<div class="nt-a"><small>${new Date(h.t).toLocaleDateString(undefined,{month:"short",day:"numeric",year:"numeric"})}${h.lost?" · text changed, not found":""}</small><button class="ghost" data-go="${h.id}">Go to</button><button class="ghost" data-del="${h.id}">Delete</button></div></div>`});
  $("ntList").innerHTML=html||`<p class="tiny">${HL.length?"No highlights match.":"No highlights yet. In the reviewer, select any text and pick a colour or Note."}</p>`;
  $("ntCt").textContent=`${list.length} of ${HL.length}`;
}
function openNotes(){
  openOvl("My highlights and notes",`<div class="nt-tools"><input type="search" id="ntQ" placeholder="Search your highlights and notes" aria-label="Search highlights and notes">${Object.keys(HLCOL).map(c=>`<button class="sw sw-${c}" data-fc="${c}" aria-pressed="${!!ntFilter.c[c]}" aria-label="Show ${HLNAME[c]}" title="${HLNAME[c]}"></button>`).join("")}<span class="tiny" id="ntCt"></span></div>
  <div class="nt-list" id="ntList"></div>
  <div class="nt-io"><span class="tiny" style="flex-basis:100%">Saved in this browser only. Keep a backup before clearing site data or switching devices.</span><button class="ghost" id="ntCopy">Copy backup</button><button class="ghost" id="ntDl">Download backup</button><button class="ghost" id="ntImp">Restore from backup…</button><div id="ntImpBox" hidden style="flex-basis:100%"><textarea id="ntImpT" rows="4" placeholder="Paste a backup here"></textarea><button class="primary" id="ntImpGo" style="margin-top:6px">Restore</button> <span class="tiny" id="ntImpMsg"></span></div></div>`);
  $("ntQ").value=ntFilter.q;renderNotes();$("ntQ").focus();
}
document.addEventListener("input",e=>{if(e.target.id==="ntQ"){ntFilter.q=e.target.value;renderNotes()}});
$("ovlB").addEventListener("click",e=>{
  const fc=e.target.closest("[data-fc]");if(fc){ntFilter.c[fc.dataset.fc]=ntFilter.c[fc.dataset.fc]?0:1;fc.setAttribute("aria-pressed",!!ntFilter.c[fc.dataset.fc]);renderNotes();return}
  const g=e.target.closest("[data-go]");if(g&&e.target.closest(".nt-i")){const h=HL.find(x=>x.id===g.dataset.go);closeOvl();gotoHL(h);return}
  const d=e.target.closest("[data-del]");if(d){unpaint(d.dataset.del);HL=HL.filter(x=>x.id!==d.dataset.del);saveHL();renderNotes();return}
  const id=e.target.id;
  if(id==="ntCopy"){const t=JSON.stringify({v:1,hl:HL});(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>{e.target.textContent="Copied"},()=>{$("ntImpBox").hidden=false;$("ntImpT").value=t;$("ntImpT").select();$("ntImpMsg").textContent="Copy this text and keep it somewhere safe."})}
  else if(id==="ntDl")saveFile(`reviewer-notes-${new Date().toISOString().slice(0,10)}.json`,JSON.stringify({v:1,hl:HL},null,1),e.target);
  else if(id==="ntImp"){$("ntImpBox").hidden=!$("ntImpBox").hidden;$("ntImpT").focus()}
  else if(id==="ntImpGo"){try{const d=JSON.parse($("ntImpT").value);const arr=Array.isArray(d)?d:d.hl;let n=0;
      arr.forEach(h=>{if(h&&h.id&&h.sec&&typeof h.q==="string"&&!HL.some(x=>x.id===h.id)){HL.push({id:String(h.id),sec:String(h.sec),s:+h.s||0,e:+h.e||0,q:h.q,pre:String(h.pre||""),suf:String(h.suf||""),c:HLCOL[h.c]?h.c:"y",n:String(h.n||""),t:+h.t||Date.now()});n++}});
      saveHL();document.querySelectorAll("mark.hl").forEach(mk=>unpaint(mk.dataset.hid));SECS.forEach(paintSection);renderNotes();$("ntImpMsg").textContent=`Restored ${n} new item${n===1?"":"s"}.`}
    catch(err){$("ntImpMsg").textContent="That is not a valid backup."}}
});
function gotoHL(h){
  if(!h)return;if(document.body.classList.contains("inquiz"))setFocus(false);setTab("rev");
  const mk=marksOf(h.id)[0]||document.getElementById(h.sec);if(!mk)return;goTo(mk);
  marksOf(h.id).forEach(x=>{x.classList.add("act");setTimeout(()=>x.classList.remove("act"),1800)});
}
/* universal-search hook (see runGS) */
function noteHits(toks){return noteItems().filter(h=>toks.every(w=>(h.q+" "+h.n).toLowerCase().includes(w))).map(h=>({h,t:h.n?`${h.q} — Note: ${h.n}`:h.q,sec:document.getElementById(h.sec)}))}

/* ---------- 3. NCC vs FC comparison ---------- */
const SRCOF={}, DERIV={};
Object.entries(CODAL).forEach(([k,c])=>{if(c.s){SRCOF[k]=c.s;c.s.forEach(x=>(DERIV[x]=DERIV[x]||[]).push(k))}});
const STOP=new Set("the a an of and or to in on by for with as at be is are was shall which that its his her their from this any such".split(" "));
function stripNote(p){return p.replace(/\s*\((?:n|[^()]{0,60}\d[^()]{0,60})\)\s*\.?\s*$/,"")}
function toks(keys){
  const out=[];keys.forEach((k,ki)=>{const c=CODAL[k];if(!c)return;
    if(keys.length>1)out.push({src:c.l,k:"§"+k});
    c.p.map((p,i,a)=>i===a.length-1?stripNote(p):p).forEach((p,i)=>{if(i)out.push({w:"\n",k:"\n"+ki+"."+i});(p.match(/\S+/g)||[]).forEach(w=>out.push({w,k:w.toLowerCase().replace(/[^\p{L}\p{N}]/gu,"")||w}))})});
  return out;
}
function diff(a,b){
  const n=a.length,m=b.length,dp=Array.from({length:n+1},()=>new Uint16Array(m+1));
  for(let i=n-1;i>=0;i--){const r=dp[i],r1=dp[i+1];for(let j=m-1;j>=0;j--)r[j]=a[i].k===b[j].k?r1[j+1]+1:(r1[j]>r[j+1]?r1[j]:r[j+1])}
  const ka=new Uint8Array(n),kb=new Uint8Array(m),pairs=[];let i=0,j=0;
  while(i<n&&j<m){if(a[i].k===b[j].k){ka[i]=kb[j]=1;pairs.push([i,j]);i++;j++}else if(dp[i+1][j]>=dp[i][j+1])i++;else j++}
  // drop lone matched filler words stranded between changes ("of", "the"): they read as noise
  pairs.forEach(([x,y],p)=>{const prev=pairs[p-1],next=pairs[p+1];
    const alone=!(prev&&prev[0]===x-1&&prev[1]===y-1)&&!(next&&next[0]===x+1&&next[1]===y+1);
    if(alone&&STOP.has(a[x].k)&&x>0&&y>0&&(!ka[x-1]||!kb[y-1])){ka[x]=kb[y]=0}});
  return [ka,kb];
}
function renderSide(t,keep,tag){
  const out=[];let run=null;
  const flush=()=>{if(run){out.push(`<${tag}>${run.join(" ")}</${tag}>`);run=null}};
  t.forEach((x,i)=>{
    if(x.src){flush();out.push(`\x00<span class="cmp-src">${esc0(x.src)}</span>\x00`);return}
    if(x.w==="\n"){flush();out.push("\x00<br>\x00");return}
    if(!keep[i])(run=run||[]).push(esc0(x.w));else{flush();out.push(esc0(x.w))}});
  flush();
  return out.join(" ").replace(/ ?\x00 ?/g,"");
}
function cmpHTML(k){
  let olds,news,oldKeys,newKeys;
  if(SRCOF[k]){newKeys=[k];oldKeys=SRCOF[k]}else if(DERIV[k]){oldKeys=[k];newKeys=DERIV[k]}else return "";
  olds=toks(oldKeys);news=toks(newKeys);
  const [ka,kb]=diff(olds,news);
  const words=t=>t.filter(x=>!x.src&&x.w!=="\n");
  const add=news.filter((x,i)=>!kb[i]&&!x.src&&x.w!=="\n").length,rem=olds.filter((x,i)=>!ka[i]&&!x.src&&x.w!=="\n").length;
  const kept=Math.round(100*(words(news).length-add)/Math.max(1,words(news).length));
  const fk=newKeys[0],c=CODAL[fk],note=(c.p[c.p.length-1].match(/\(([^()]*)\)\s*\.?\s*$/)||[])[1];
  const lab=x=>CODAL[x]?CODAL[x].l:x;
  const same=!add&&!rem;
  const st=same?"Same wording":`${kept}% of the FC wording kept · ${add} word${add===1?"":"s"} added · ${rem} removed`;
  return `<div class="cmp uichrome${same?" same":""}" data-cmpk="${esc0(k)}"><div class="cmp-h"><b>${esc0(newKeys.map(lab).join(", "))} ← ${esc0(oldKeys.map(lab).join(", ").replace(/Civil Code, /g,"NCC "))}</b><span class="cmp-st">${st}${note?` · source note “(${esc0(note)})” = ${c.sv?"taken as is":"amended"}`:""}</span><span class="cmp-key"><del>removed</del><ins>added</ins></span></div>`+
    `<div class="cmp-cols"><div class="cmp-old"><div class="cmp-lab">Civil Code (old)${oldKeys[0].startsWith("PD603")?" / P.D. 603":""}</div>${renderSide(olds,ka,"del")}</div><div class="cmp-new"><div class="cmp-lab">Family Code (now)</div>${renderSide(news,kb,"ins")}</div></div></div>`;
}
function cmpLabel(k){
  const other=SRCOF[k]||DERIV[k]||[];const fc=!!SRCOF[k];
  const nums=other.map(x=>x.split(" ")[1]);const pd=other[0]&&other[0].startsWith("PD603");
  return `Compare with ${fc?(pd?"P.D. 603":"Civil Code"):"Family Code"} Art${nums.length>1?"s":""}. ${nums.length>3?nums[0]+"–"+nums[nums.length-1]:nums.join(", ")}`;
}
/* pop-ups: a compare button on FC articles that have a Civil Code source (and the reverse) */
const _artHTML=artHTML;
artHTML=function(key,i){
  const h=_artHTML(key,i),k=key.split("#")[0];
  if(!SRCOF[k]&&!DERIV[k])return h;
  return h.replace('<div class="cp-foot">',`<div class="cp-foot"><button class="ghost" data-pcmp="${esc0(k)}" aria-expanded="false">${esc0(cmpLabel(k))}</button>`);
};
CP.addEventListener("click",e=>{const b=e.target.closest("[data-pcmp]");if(!b)return;
  const art=b.closest(".cp-art"),ex=art.querySelector(".cmp");
  if(ex){ex.remove();b.setAttribute("aria-expanded","false");if(!CP.querySelector(".cmp"))CP.classList.remove("wide")}
  else{art.querySelector(".cp-txt").insertAdjacentHTML("afterend",cmpHTML(b.dataset.pcmp));b.setAttribute("aria-expanded","true");CP.classList.add("wide")}
  cpPinned=true;placePop()});
/* reviewer: a compare button under each codal block that has a counterpart */
function codalKeys(el){return (el.dataset.ck||"").split(/\s+/).filter(Boolean).map(x=>x.replace("_"," "))}
document.querySelectorAll("#rcontent .codal[data-ck]").forEach(el=>{
  const ks=codalKeys(el).filter(k=>SRCOF[k]||DERIV[k]).slice(0,3);if(!ks.length)return;
  const row=document.createElement("div");row.className="cmprow uichrome";
  row.innerHTML=ks.map(k=>`<button class="ghost cmpbtn" data-rcmp="${esc0(k)}" aria-expanded="false">${ks.length>1?esc0(CODAL[k].l.replace(/^.*?Art/,"Art"))+": ":""}${esc0(cmpLabel(k))}</button>`).join(" ");
  el.after(row);
});
$("rcontent").addEventListener("click",e=>{const b=e.target.closest("[data-rcmp]");if(!b)return;
  const row=b.closest(".cmprow"),k=b.dataset.rcmp,ex=row.querySelector(`.cmp[data-cmpk="${k}"]`);
  if(ex){ex.remove();b.setAttribute("aria-expanded","false")}else{row.insertAdjacentHTML("beforeend",cmpHTML(k));b.setAttribute("aria-expanded","true")}});
function secCmpKeys(sec){const out=[];sec.querySelectorAll(".codal[data-ck]").forEach(el=>codalKeys(el).forEach(k=>{if(SRCOF[k]&&!out.includes(k))out.push(k)}));return out.sort((a,b)=>+a.split(" ")[1]-+b.split(" ")[1])}
function openCmpAll(){
  const sec=SECS[curSec],ks=secCmpKeys(sec);
  openOvl(`What the Family Code changed · ${sec.dataset.short}`,`<div class="cmp-ovl"><label class="chip cmp-only" for="cmpOnly"><input type="checkbox" id="cmpOnly"><span>Hide articles taken without change</span></label><p class="tiny" style="margin:0 0 10px">Left: the Civil Code article(s) named in each FC article's source note. <del style="background:var(--bad-soft);color:var(--bad)">Struck</del> words were dropped; <ins style="background:var(--good-soft);color:var(--good);text-decoration:none;font-weight:700">bold green</ins> words are new. “(n)” articles are new and have no counterpart.</p>${ks.map(cmpHTML).join("")||"<p>No Family Code articles with a Civil Code source in this section.</p>"}</div>`);
  $("ovl").classList.add("wide");
}
document.addEventListener("change",e=>{if(e.target.id==="cmpOnly")document.querySelectorAll(".cmp-ovl .cmp.same").forEach(x=>x.hidden=e.target.checked)});
const _closeOvl=closeOvl;closeOvl=function(){_closeOvl();$("ovl").classList.remove("wide")};

/* ---------- file saves: the artifact viewer only saves files through the "downloads" capability ---------- */
let DL=null;
if(window.claude&&typeof window.claude.use==="function")window.claude.use("downloads").then(d=>{DL=d}).catch(()=>{});
function saveFile(name,data,btn){
  const say=t=>{if(btn){const o=btn.dataset.lab||btn.textContent;btn.dataset.lab=o;btn.textContent=t;setTimeout(()=>{btn.textContent=o},2600)}};
  if(DL){DL.save({filename:name,data}).then(()=>say("Saved"),err=>say(err&&err.code==="declined"?"Not saved":err&&err.code==="rate_limited"?"Try again":"Saving unavailable here"));return}
  if(window.claude){say("Saving unavailable here");return}
  // a local copy of the page, outside the artifact viewer: an ordinary download
  const a=document.createElement("a");a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data]));a.download=name;document.body.appendChild(a);a.click();a.remove();
}
function savePdf(id,btn){
  const name=id==="all"?"Summary sheets - all topics.pdf":`Summary sheet - ${(document.getElementById(id)||{dataset:{}}).dataset.short||id}.pdf`;
  btn.textContent="Preparing…";
  fetch(`sheets/${id}.pdf`).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(b=>{btn.textContent=btn.dataset.lab||btn.textContent;saveFile(name,b,btn)},()=>{btn.textContent="PDF unavailable";setTimeout(()=>{btn.textContent=btn.dataset.lab},2600)});
}

/* ---------- 4. summary sheets ---------- */
const SHEETS=Object.fromEntries([...$("sheets").content.querySelectorAll(".sheet")].map(s=>[s.dataset.sec,s]));
let svSec=null;
function openSheet(id){
  id=id||SECS[curSec].id;svSec=id;
  $("svSec").innerHTML=SECS.filter(s=>SHEETS[s.id]).map((s,i)=>`<option value="${s.id}"${s.id===id?" selected":""}>${SECS.indexOf(s)+1}. ${esc0(s.dataset.title)}</option>`).join("");
  $("svPaper").value=store.get("pfr_paper","8.5in 13in");
  $("svBody").innerHTML="";$("svBody").appendChild(SHEETS[id].cloneNode(true));
  $("sheetView").hidden=false;document.body.style.overflow="hidden";
  $("svLen").value=store.get("pfr_sheetlen","one");
  const fit=prepSheets([id],$("svPaper").value,true)[0];
  $("svFit").textContent=(fit.pages>1?`Prints on ${fit.pages} pages at ${fit.pt} pt`:`Prints on one page at ${fit.pt} pt`)+(fit.cut.length?`. To fit, the printout leaves out ${fit.cut.join("; ")}. Everything stays on screen; choose “Full” to print it all.`:".");
  $("svX").focus();
}
function closeSheet(){$("sheetView").hidden=true;document.body.style.overflow="";$("printRoot").innerHTML=""}
function paperPx(paper,m){
  m=m||0.4;const [w,h]=paper.split(" ").map(v=>parseFloat(v)*(v.endsWith("mm")?96/25.4:96));
  const mg=m*96;return {W:w-2*mg,H:h-2*mg,css:`@page{size:${paper};margin:${m}in}`};
}
/* Fill #printRoot with the sheets. "one": shrink the type, then leave out the least essential parts (trap
   explanations, then cases or professor notes, then traps) until each sheet fits one page; "full": 8 pt, all parts. */
function prepSheets(ids,paper,measureOnly,len){
  len=len||store.get("pfr_sheetlen","one");
  const P=paperPx(paper),root=$("printRoot");root.innerHTML="";root.className="measure";
  let ps=document.getElementById("pageStyle");if(!ps){ps=document.createElement("style");ps.id="pageStyle";document.head.appendChild(ps)}ps.textContent=P.css;
  const PMAX=9,PMIN=7;
  const res=ids.map(id=>{
    const sh=SHEETS[id].cloneNode(true);sh.style.width=P.W+"px";root.appendChild(sh);
    const fits=pt=>{sh.style.fontSize=pt+"pt";return sh.offsetHeight<=P.H};
    const shrink=()=>{let pt=PMAX;while(pt>PMIN&&!fits(pt))pt-=0.25;return pt};
    const cut=[];
    // leave out items from the end of a list until the sheet fits at the smallest size
    const trim=(sel,blk,name)=>{const it=[...sh.querySelectorAll(sel)];let n=0;
      for(let k=it.length-1;k>=0&&!fits(PMIN);k--){it[k].classList.add("cut");n++}
      if(n){if(n===it.length){const b=sh.querySelector(blk);if(b)b.classList.add("cut")}cut.push(n===it.length?`all ${n} ${name}`:`${n} of ${it.length} ${name}`)}};
    let pt=len==="full"?8:shrink();
    if(len!=="full"&&!fits(pt)){
      sh.classList.add("h-why");cut.push("trap explanations");
      if(sh.querySelector(".op-check")){trim(".op-cases li",".op-cases","cases");trim(".op-traps .note.trap",".op-traps","quiz traps")}
      else{trim(".op-prof li",".op-prof","professor's points");trim(".op-cases li",".op-cases","cases")}
      pt=shrink();
      if(!fits(pt)){while(pt>6.25&&!fits(pt))pt-=0.25}          // a long checklist alone: go a little smaller
    }
    fits(pt);const pages=Math.max(1,Math.ceil((sh.offsetHeight-2)/P.H));
    return {id,pt:Math.round(pt*100)/100,cut,pages};
  });
  root.className="";if(measureOnly)root.innerHTML="";
  return res;
}
function printSheets(ids){
  const paper=$("svPaper").value;store.set("pfr_paper",paper);
  prepSheets(ids,paper,false);document.body.classList.add("printing");
  const done=()=>{document.body.classList.remove("printing");$("printRoot").innerHTML="";removeEventListener("afterprint",done)};
  addEventListener("afterprint",done);
  try{window.print()}catch(e){done();$("svFit").textContent="Printing is blocked here. Use Save PDF instead, then print the PDF."}
  setTimeout(()=>{if(document.body.classList.contains("printing")&&!matchMedia("print").matches)done()},4000);
}
$("svSec").onchange=()=>openSheet($("svSec").value);
$("svPaper").onchange=()=>{store.set("pfr_paper",$("svPaper").value);openSheet(svSec)};
$("svLen").onchange=()=>{store.set("pfr_sheetlen",$("svLen").value);openSheet(svSec)};
$("svPrint").onclick=()=>printSheets([svSec]);
$("svPrintAll").onclick=()=>printSheets(SECS.map(s=>s.id).filter(id=>SHEETS[id]));
$("svX").onclick=closeSheet;
["svPdf","svPdfAll"].forEach(b=>{$(b).dataset.lab=$(b).textContent});
$("svPdf").onclick=()=>savePdf(svSec,$("svPdf"));$("svPdfAll").onclick=()=>savePdf("all",$("svPdfAll"));
window.prepSheets=prepSheets;

/* ---------- 4b. finals codal sheet: key provisions and enumerations of every topic (app/provsheet.py) ---------- */
const PSHEET=$("provsheet").content.querySelector(".psheet"),PS_MAXP=5;
/* Fit the sheet to at most five pages: the largest type size from 8.5 pt down to 6.5 pt that fits. */
function prepProv(paper,measureOnly){
  const P=paperPx(paper,0.3),root=$("printRoot");root.innerHTML="";root.className="measure";
  let ps=document.getElementById("pageStyle");if(!ps){ps=document.createElement("style");ps.id="pageStyle";document.head.appendChild(ps)}ps.textContent=P.css;
  const sh=PSHEET.cloneNode(true);sh.style.width=P.W+"px";root.appendChild(sh);
  // lay the two-column body out as one page-high strip: the columns it overflows into = columns printed
  const bd=sh.querySelector(".ps-b"),hd=sh.querySelector(".ps-h");
  // (the page-one header becomes a spacer at the top of the first column, twice its height: it spans both)
  const pages=pt=>{sh.style.fontSize=pt+"pt";const sp=document.createElement("div");sp.style.height=2*hd.offsetHeight+"px";bd.prepend(sp);
    bd.style.height=P.H+"px";bd.style.columnFill="auto";
    const gap=parseFloat(getComputedStyle(bd).columnGap)||0,cols=Math.round((bd.scrollWidth+gap)/((bd.clientWidth+gap)/2));
    bd.style.height="";bd.style.columnFill="";sp.remove();return Math.max(1,Math.ceil(cols/2))};
  let pt=8.5;while(pt>6.75&&pages(pt)>PS_MAXP)pt-=0.25;
  const n=pages(pt);sh.style.fontSize=pt+"pt";root.className="";if(measureOnly)root.innerHTML="";
  return {pt:Math.round(pt*100)/100,pages:n};
}
function openProv(t){
  $("pvPaper").value=store.get("pfr_paper","8.5in 13in");
  if(!$("pvBody").firstChild){
    $("pvBody").appendChild(PSHEET.cloneNode(true));
    $("pvJump").innerHTML='<option value="">Jump to a topic…</option>'+[...$("pvBody").querySelectorAll(".ps-t")].map(s=>`<option value="${s.dataset.t}">${esc0(s.querySelector("h3").textContent.replace(/^\d+/,m=>m+". "))}</option>`).join("");
  }
  $("provView").hidden=false;document.body.style.overflow="hidden";
  const f=prepProv($("pvPaper").value,true);
  $("pvFit").textContent=`${$("pvBody").querySelectorAll(".ps-a").length} provisions across ${$("pvBody").querySelectorAll(".ps-t").length} topics. Prints on ${f.pages} page${f.pages>1?"s":""} at ${f.pt} pt, two columns.`;
  if(t){const s=$("pvBody").querySelector(`.ps-t[data-t="${t}"]`);if(s)s.scrollIntoView({block:"start"})}else $("pvBody").scrollTop=0;
  $("pvX").focus();
}
function closeProv(){$("provView").hidden=true;document.body.style.overflow="";$("printRoot").innerHTML=""}
function printProv(){
  const paper=$("pvPaper").value;store.set("pfr_paper",paper);
  prepProv(paper,false);document.body.classList.add("printing");
  const done=()=>{document.body.classList.remove("printing");$("printRoot").innerHTML="";removeEventListener("afterprint",done)};
  addEventListener("afterprint",done);
  try{window.print()}catch(e){done();$("pvFit").textContent="Printing is blocked here. Use Save PDF instead, then print the PDF."}
  setTimeout(()=>{if(document.body.classList.contains("printing")&&!matchMedia("print").matches)done()},4000);
}
$("pvJump").onchange=()=>{const v=$("pvJump").value;if(v){$("pvBody").querySelector(`.ps-t[data-t="${v}"]`).scrollIntoView({block:"start"})}$("pvJump").value=""};
$("pvPaper").onchange=()=>{store.set("pfr_paper",$("pvPaper").value);const f=prepProv($("pvPaper").value,true);$("pvFit").textContent=$("pvFit").textContent.replace(/Prints on .*$/,`Prints on ${f.pages} page${f.pages>1?"s":""} at ${f.pt} pt, two columns.`)};
$("pvPrint").onclick=printProv;$("pvX").onclick=closeProv;
$("pvPdf").dataset.lab=$("pvPdf").textContent;
$("pvPdf").onclick=()=>{const b=$("pvPdf");b.textContent="Preparing…";
  fetch("sheets/codal.pdf").then(r=>{if(!r.ok)throw 0;return r.blob()}).then(x=>{b.textContent=b.dataset.lab;saveFile("Finals codal sheet - PFR.pdf",x,b)},()=>{b.textContent="PDF unavailable";setTimeout(()=>{b.textContent=b.dataset.lab},2600)})};
window.openProv=openProv;window.prepProv=prepProv;

/* ---------- 5. written problems: the reviewer's Q&A boxes and drills, moved to the Quiz tab (app/probs.py) ---------- */
const PROBS=(()=>{const d=document.createElement("div");d.append($("probs").content.cloneNode(true));
  const m={};d.querySelectorAll(".pb-sec").forEach(x=>{m[x.dataset.sec]=x});return m})();
const probCount=id=>{const x=PROBS[id];return x?x.querySelectorAll(".ex").length+x.querySelectorAll(".pb-g>ol>li").length:0};
let pbSec=null;
function openProbs(id){
  const ids=SECS.map(s=>s.id).filter(i=>PROBS[i]);if(!ids.length)return;
  pbSec=id&&PROBS[id]?id:(PROBS[pbSec]?pbSec:(PROBS[SECS[curSec].id]?SECS[curSec].id:ids[0]));
  const opts=ids.map(i=>{const s=SECS.find(x=>x.id===i);return `<option value="${i}"${i===pbSec?" selected":""}>${esc0(s.dataset.title||i)} (${probCount(i)})</option>`}).join("");
  openOvl("Written problems",`<div class="pb-tools"><select id="pbSel" aria-label="Topic">${opts}</select><button class="ghost" id="pbAll" type="button">Show all answers</button><span class="tiny" id="pbCt"></span></div><p class="tiny pb-note">Problems and worked questions from the reviewer. Try each one, then tap <b>Show answer</b>.</p><div id="pbBody"></div>`);
  $("ovl").classList.add("wide");renderProbs();
  $("pbSel").onchange=()=>{pbSec=$("pbSel").value;renderProbs()};
  $("pbAll").onclick=()=>{const on=$("pbAll").textContent.startsWith("Show");$("pbBody").querySelectorAll(".ex").forEach(x=>x.classList.toggle("open",on));$("pbAll").textContent=on?"Hide all answers":"Show all answers";pbCt()};
}
function pbCt(){const all=$("pbBody").querySelectorAll(".ex").length,o=$("pbBody").querySelectorAll(".ex.open").length;$("pbCt").textContent=all?`${o} of ${all} answers shown`:""}
function renderProbs(){
  const b=$("pbBody");b.innerHTML="";b.append(PROBS[pbSec].cloneNode(true));
  b.querySelectorAll(".ex").forEach((x,i)=>{const a=x.querySelector(".a");if(!a)return;
    const bt=document.createElement("button");bt.type="button";bt.className="ghost pb-show";bt.textContent="Show answer";a.before(bt)});
  b.scrollTop=0;$("ovl").scrollTop=0;$("pbAll").textContent="Show all answers";pbCt();
}
$("ovl").addEventListener("click",e=>{const bt=e.target.closest(".pb-show");if(!bt)return;const x=bt.closest(".ex");x.classList.toggle("open");bt.textContent=x.classList.contains("open")?"Hide answer":"Show answer";pbCt()});
(function(){const n=SECS.reduce((t,s)=>t+probCount(s.id),0);if(!n)return;
  const b=document.createElement("button");b.className="ghost";b.id="probsBtn";b.type="button";b.title="Practice problems and worked questions, with answers you reveal one at a time";
  b.innerHTML=`Written problems <em>${n}</em>`;$("browseBtn").before(b);b.onclick=()=>openProbs();})();

/* ---------- reviewer tools row, Esc, init ---------- */
(function initTools(){
  const row=document.createElement("div");row.className="rtools uichrome";
  row.innerHTML=`<button class="ghost" id="sheetBtn" title="A compact summary of this topic, ready to print">Summary sheet</button><button class="ghost" id="cmpBtn" title="Every Family Code article in this section beside the Civil Code text it replaced">NCC ↔ FC changes <em id="cmpCt"></em></button><button class="ghost" id="provBtn" title="The key provisions and enumerations of every topic, about five printed pages">Codal sheet</button><button class="ghost" id="notesBtn" title="Your highlights and notes (select text in the reviewer to add one)">My notes <em id="notesCt"></em></button>`;
  document.querySelector("#rmain .legend").before(row);
  $("sheetBtn").onclick=()=>openSheet();$("provBtn").onclick=()=>openProv(SECS[curSec]&&SECS[curSec].id);$("cmpBtn").onclick=openCmpAll;$("notesBtn").onclick=openNotes;
})();
function updTools(){
  const n=secCmpKeys(SECS[curSec]).length;$("cmpBtn").hidden=!n;$("cmpCt").textContent=n;
  $("notesCt").textContent=HL.length||"";
}
const _openSec=openSec;openSec=function(i,s){_openSec(i,s);updTools();hideBar();closeEdit()};
document.addEventListener("keydown",e=>{
  if(e.key!=="Escape")return;
  // over a sheet, an article pop-up opened by a click closes first; one that only followed the mouse closes with the sheet
  if((!$("sheetView").hidden||!$("provView").hidden)&&typeof CP!=="undefined"&&!CP.hidden){if(cpPinned)return;closePop()}
  if(!$("sheetView").hidden){e.preventDefault();e.stopImmediatePropagation();closeSheet();return}
  if(!$("provView").hidden){e.preventDefault();e.stopImmediatePropagation();closeProv();return}
  if(!ED.hidden){e.preventDefault();e.stopImmediatePropagation();saveHL();closeEdit();return}
  if(!BAR.hidden){e.stopImmediatePropagation();hideBar();getSelection().removeAllRanges();return}
  if(!$("rdPanel").hidden){e.preventDefault();e.stopImmediatePropagation();toggleRD(false);$("rdBtn").focus();return}
  if(READING&&tabNow()==="rev"&&CP.hidden&&$("ovl").hidden&&$("gsres").hidden){e.preventDefault();e.stopImmediatePropagation();setReading(false)}
},true);
SECS.forEach(paintSection);
if(HL.some(h=>h.lost))store.set("pfr_hl",HL);
updTools();syncModes();

/* ---------- 6. quiz reading aids: question first, fact colours, strike-out, two columns ---------- */
/* Sentence ends in a stem. Markers (article links) are masked first so "Art. 34" inside one never splits. */
const QX_ABBR=/(?:\b(?:Art|Arts|Sec|Secs|No|Nos|vs|v|Mr|Mrs|Ms|Dr|Atty|Jr|Sr|Inc|Co|St|par|Par|Gen|Hon|Fr|Rev|Corp|Bros|Sto|Sta)|\b[A-Z]\.[A-Z]|\be\.g|\bi\.e|\bcf)$/;
function qxMask(s){return s.replace(MRX,m=>"x".repeat(m.length))}
function qxSentences(s){
  const m=qxMask(s), cuts=[0];const re=/[.?!]["'”’)]{0,2}\s+(?=["'“‘(]?[A-Z0-9])/g;let r;
  while((r=re.exec(m))){if(m[r.index]==="."&&QX_ABBR.test(m.slice(Math.max(0,r.index-6),r.index)))continue;cuts.push(r.index+r[0].length)}
  return cuts.map((c,i)=>s.slice(c,cuts[i+1]??s.length));
}
const QX_FILLER=/^(?:decide|rule|explain|choose the best answer|choose the correct answer|answer|why|discuss|resolve)(?: the (?:case|issue|motion|matter))?(?: briefly)?(?: with reasons)?[.?!:]?\s*$/i;
/* The call of the question: the last sentence when it asks something ("…?" or "The marriage is:"), pulled out
   of a long stem so it can be read first. Returns null when the stem is short or has no clear call. */
function qxCall(stem){
  const s=String(stem||"").trim();if(s.length<200)return null;
  const lead=/^((?:State|Determine|Identify|Classify|Indicate) whether [^:]{10,150}:)\s+/.exec(s);
  if(lead)return {call:lead[1],facts:s.slice(lead[0].length)};
  const ss=qxSentences(s);if(ss.length<2)return null;
  let n=1, call=ss[ss.length-1].trim();
  if(QX_FILLER.test(call)){const prev=ss[ss.length-2].trim();if(!/\?$/.test(prev))return null;call=prev;n=2}
  if(!/[?:]\s*$/.test(call)&&!/^(?:Rule on|Discuss|Decide on|Resolve|Explain|Determine|Identify|Classify)\b.{8,}\.$/.test(call)&&n<2)return null;
  const facts=ss.slice(0,ss.length-n).join("").trim();
  if(facts.length<80||call.length>260)return null;
  return {call,facts};
}

/* Fact colours: numbers, ages, years, durations and amounts share one colour; each person gets their own. */
const QX_NW=BLUR_NUMW.split("|").sort((a,b)=>b.length-a.length).join("|");
const QX_MON="January|February|March|April|May|June|July|August|September|October|November|December|(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\\.?";
const QX_NUM=new RegExp([
  String.raw`(?:${QX_MON})\s\d{1,2},?\s(?:1[89]|20)\d\d\b`,String.raw`\b\d{1,2}\s(?:${QX_MON})\s(?:1[89]|20)\d\d\b`,String.raw`\b(?:${QX_MON})\s(?:1[89]|20)\d\d\b`,
  String.raw`(?:\bP|\bPHP|\bPhp|\bUS\$|\$|₱)\s?\d(?:[\d,.]*\d)?(?:\s?(?:million|billion|thousand|M|K)\b)?`,String.raw`\b\d(?:[\d,.]*\d)?\s(?:pesos|million|billion|thousand)\b`,
  String.raw`\b(?:aged?|ages? of)\s(?:\d{1,2}|${QX_NW})(?:\s(?:and|to|or)\s(?:\d{1,2}|${QX_NW}))?\b`,String.raw`\b\d{1,2}-year-old\b`,
  String.raw`\b\d{1,3}/\d{1,3}\b`,
  NUMRX.source,
  String.raw`(?<!(?:No\.|Nos\.|Act|Art\.|Arts\.|Article|Articles|Sec\.|Section|R\.A\.|RA|G\.R\.|Rule|Book|Title|Chapter|Articles?\s\d+\sand|par\.|paragraph|P|No|Blg\.)\s?)(?<![-/])\b(?:(?:1[89]|20)\d\d|\d{1,3})\b(?![.,]\d|\)|-[a-z]\b)(?!\s?(?:of the|FC|NCC|Family Code|Civil Code)\b)`
].join("|"),"gi");
const QX_STOP=new Set(("A I The This That These Those There Then When While Where If In On At Of For From By To As An And Or But After Before During Since Upon Under Until " +
  "Is Was Are Were Will Would Can Could May Might Must Should Shall Does Did Do Has Had Have Which Who Whom Whose What Why How Not No Yes Both Neither Either None All Each " +
  "True False Choose Decide Rule State Determine Identify Explain Answer Discuss Which Assuming Suppose Supposing Meanwhile However Later Thereafter Subsequently " +
  "Mr Mrs Ms Dr Atty Judge Justice Fr Rev Father Sister Mayor Senator Congressman Governor Pastor Bishop Imam Consul Ambassador Captain Hon " +
  "Art Arts Article Articles Sec Section Code Civil Family Penal Revised Rules Rule Court Courts Supreme Trial Regional Municipal Appeals Shari Sharia Office Registrar Register Local General " +
  "Republic Act Acts Philippines Philippine Filipino Filipina Filipinos American Americans Japanese Chinese Korean Spanish Australian Canadian British German French Indian Saudi Muslim Muslims Christian Catholic Roman Church Islamic God " +
  "Manila Quezon City Province Japan China Korea Spain Canada Australia Germany France India Arabia Hong Kong Singapore Dubai Nevada Las Vegas California USA US UK Guam Cebu Davao Makati Pasig Taguig Batangas Laguna Cavite " +
  "Constitution Congress Senate House Department Bureau Agency Commission Ombudsman Government President Secretary Department Hospital University Bank Company Corporation Inc " +
  "January February March April May June July August September October November December Monday Tuesday Wednesday Thursday Friday Saturday Sunday Christmas " +
  "NCC FC RPC RTC CA SC PSA NSO DSWD OFW Jr Sr II III It Its According Between Among Following Although Because Despite Without Within Through Unless Except Whether Here Every Some Any Only Also Thus Hence Further Moreover " +
  "Gazette Official Million Billion Hotel Declaration Nullity Marriage Month National Policy Agreement Authority Decree School Grade Fort Zoo Commerce Rights Principle Control Law Laws Baptist Mosque Temple Chapel Cathedral Parish Bar Exam Examinations " +
  "London Tokyo Hongkong New York States United Kingdom Maryland Texas Leyte Tarlac Bataan Calatagan Palo Pampanga Bulacan Iloilo Bacolod Baguio Zamboanga Mindanao Visayas Luzon Italy Italian Rome Vatican Thailand Indonesia Malaysia Vietnam Taiwan Kuwait Qatar Europe Asia " +
  "Islam Blg Marikina Presbyterian Minister Catholics England Boracay Seoul South North Flight Oriental Airlines Greece Libya They Psychological Incapacity Petition Barcelona Los Angeles Bigamy Kenya Embassy Palawan Baby Bethel Rolls Royce Title Book Chapter Mercedes Benz Typhoon Ondoy Vda Metro African Egypt Mabuhay " +
  "Tolentino Uribe Sempio Diy Paras Jurado Pineda Rabuya Balane Caguioa Tanada Tuvera Jan Feb Mar Apr Jun Jul Aug Sep Sept Oct Nov Dec").split(" "));
const QX_VERBISH=/^(?:and|or|was|is|had|has|did|does|then|also|later|who|whom|whose|could|would|can|may|will|should|must|never|filed|sold|died|married|left|went|got|gave|took|knew|lived|signed|sued|told|asked|claimed|alleged|refused|agreed|wanted|bought|executed|donated|obtained|became|returned|discovered|found|learned|contracted|acquired|inherited|borrowed|paid|leased|mortgaged|committed|killed|abandoned|adopted|is|were|herself|himself)$/;
function qxNames(text){
  const m=qxMask(text), seen=new Map(), starts=new Set([0]);
  qxSentences(m).reduce((a,s)=>{starts.add(a);return a+s.length},0);
  const letters=new Set();
  for(const r of m.matchAll(/\b([B-HJ-Z])\b(?![.'’]?[A-Z0-9])(?!\.\s?[A-Z]\.)/g)){if(!/^[.,]\d/.test(m.slice(r.index+1,r.index+3)))letters.add(r[1])}
  const out=[];let skipEnd=-1;const add=w=>{if(!seen.has(w)){seen.set(w,seen.size);out.push(w)}};
  for(const r of m.matchAll(/\b([A-Z][a-z]+(?:[-'’][A-Z]?[a-z]+)?|[A-Z])\b/g)){
    const w=r[1].replace(/['’]s$/,""), i=r.index;
    if(w.length===1){
      if(w==="I")continue;
      if(w==="A"){
        if(!letters.size)continue;
        const nx=/^\s*(['’]s\b|[,;)]|\s([a-z]+))/.exec(m.slice(i+1,i+24));
        if(!nx||(nx[2]&&!QX_VERBISH.test(nx[2])&&!/(?:ed|s)$/.test(nx[2])))continue;
      }else if(!letters.has(w))continue;
      add(w);continue;
    }
    const skip=()=>{skipEnd=i+r[1].length};
    if(QX_STOP.has(w)||w.length<2){skip();continue}
    const before=m.slice(Math.max(0,i-5),i), after=m.slice(i+w.length,i+w.length+14);
    if(/\bthe\s$/i.test(before)){skip();continue}
    if(skipEnd>=0&&/^\s(?:(?:of|de|del|and)\s)?$/.test(m.slice(skipEnd,i))){skip();continue}
    if(/^\s(?:Code|Court|Act|Church|City|Province|Hospital|University|Bank|Corporation|Trial|Republic|Islands?|Street|Avenue|College|School|Hotel|Gazette|Island|Company)\b/.test(after)){skip();continue}
    const atStart=[...starts].some(st=>st<=i&&/^[\s"“(]*$/.test(m.slice(st,i)));
    if(atStart&&!new RegExp(String.raw`[^.?!\s"“(]\s+${w}\b`).test(m)&&!/^(?:['’]s\b|\sand\s[A-Z])/.test(after))continue;
    add(w);
  }
  return out;
}
let QX_FX=store.get("pfr_fx",true);
function qxPaint(root,names,{nums=true,letters=true}={}){
  if(!root)return;
  const nameRx=names.length?names.filter(n=>letters||n.length>1).map(n=>n.replace(/[-'’]/g,"\\$&")).join("|"):"";
  const parts=[nums?`(${QX_NUM.source})`:"",nameRx?String.raw`(?<![\w.])(${nameRx})(?=['’]s\b|\b)(?![.'’]?[A-Z0-9])`:""].filter(Boolean);
  if(!parts.length)return;
  const rx=new RegExp(parts.join("|"),"gi"), cs=new RegExp(nameRx?`^(?:${nameRx})$`:"^$");
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(".cref,.fx,kbd,.L,.kh")?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const nodes=[];while(w.nextNode())nodes.push(w.currentNode);
  nodes.forEach(n=>{const t=n.nodeValue;rx.lastIndex=0;let m,last=0,f=null;
    while((m=rx.exec(t))){
      let cls;
      if(nums&&m[1]!==undefined){if(m.index===0&&/^\d{1,2}\.\s/.test(t))continue;cls="fx fx-num"}
      else{const nm=m[0];if(!cs.test(nm))continue;
        if(nm==="A"){const nx=/^\s*(['’]s\b|[,;)]|\s([a-z]+))/.exec(t.slice(m.index+1,m.index+24));if(!nx||(nx[2]&&!QX_VERBISH.test(nx[2])&&!/(?:ed|s)$/.test(nx[2])))continue}
        cls="fx fx-nm fx-n"+(names.indexOf(nm)%6)}
      f=f||document.createDocumentFragment();f.append(t.slice(last,m.index));
      const sp=document.createElement("span");sp.className=cls;sp.textContent=m[0];f.append(sp);last=m.index+m[0].length}
    if(f){f.append(t.slice(last));n.replaceWith(f)}});
}

/* strike-out: per item, cleared when a new quiz starts */
let QX_STRK=new Map();
function qxStruck(){return QX_STRK.get(cur)||new Set()}
function qxToggleStrike(i){
  const q=Q[cur];if(!q||i<0||i>=q.c.length)return false;
  const s=new Set(qxStruck());s.has(i)?s.delete(i):s.add(i);QX_STRK.set(cur,s);
  qxApplyStrike();return true;
}
function qxApplyStrike(){
  const s=qxStruck();
  $("qchoices").querySelectorAll(".choice").forEach(b=>{const on=s.has(+b.dataset.i);b.classList.toggle("struck",on);
    let sr=b.querySelector(".sr-strk");if(on&&!sr){sr=document.createElement("span");sr.className="sr-strk vh";sr.textContent=" (crossed out)";b.append(sr)}else if(!on&&sr)sr.remove()});
}
{const f=startQuiz;startQuiz=function(items){QX_STRK=new Map();return f(items)}}
/* a struck choice is protected: the first click or key press un-strikes it, the next one answers */
{const f=pick;pick=function(idx){if(!(immediate&&ans[cur]!==null)&&qxStruck().has(idx)){qxToggleStrike(idx);return true}return f(idx)}}
$("qchoices").addEventListener("click",e=>{
  const b=e.target.closest("[data-i]");if(!b||b.disabled)return;
  if(QX_LP.fired){QX_LP.fired=false;e.preventDefault();e.stopImmediatePropagation();return}
  if(qxStruck().has(+b.dataset.i)){e.preventDefault();e.stopImmediatePropagation();qxToggleStrike(+b.dataset.i)}
},true);
/* long-press (touch) or right-click crosses out */
const QX_LP={t:0,x:0,y:0,fired:false,touch:false};
$("qchoices").addEventListener("pointerdown",e=>{
  QX_LP.touch=e.pointerType!=="mouse";
  const b=e.target.closest("[data-i]");if(!b||b.disabled||e.pointerType==="mouse")return;
  QX_LP.x=e.clientX;QX_LP.y=e.clientY;QX_LP.fired=false;clearTimeout(QX_LP.t);
  QX_LP.t=setTimeout(()=>{QX_LP.fired=true;qxToggleStrike(+b.dataset.i);navigator.vibrate?.(12)},480);
});
["pointerup","pointercancel","pointerleave"].forEach(ev=>$("qchoices").addEventListener(ev,()=>clearTimeout(QX_LP.t)));
$("qchoices").addEventListener("pointermove",e=>{if(Math.hypot(e.clientX-QX_LP.x,e.clientY-QX_LP.y)>10)clearTimeout(QX_LP.t)});
$("qchoices").addEventListener("contextmenu",e=>{const b=e.target.closest("[data-i]");if(!b||b.disabled)return;e.preventDefault();
  if(QX_LP.fired)return;clearTimeout(QX_LP.t);if(QX_LP.touch)QX_LP.fired=true;qxToggleStrike(+b.dataset.i)});
/* Shift+1–9 or Shift+A–E: cross out (runs before the quiz's own key handler, which would otherwise answer) */
document.addEventListener("keydown",e=>{
  if(!e.shiftKey||e.ctrlKey||e.metaKey||e.altKey||$("quiz").hidden||$("quizTab").hidden||!$("ovl").hidden)return;
  const t=e.target;if(/^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName)||t.isContentEditable)return;
  const d=/^Digit([1-9])$/.exec(e.code), l=/^Key([A-E])$/.exec(e.code);
  const i=d?+d[1]-1:l?"ABCDE".indexOf(l[1]):-1;if(i<0)return;
  if(ans[cur]!==null&&immediate)return;
  if(qxToggleStrike(i)){e.preventDefault();e.stopImmediatePropagation()}
},true);
/* H toggles the fact colours */
document.addEventListener("keydown",e=>{
  if(e.key.toLowerCase()!=="h"||e.shiftKey||e.ctrlKey||e.metaKey||e.altKey||$("quiz").hidden||$("quizTab").hidden||!$("ovl").hidden)return;
  const t=e.target;if(/^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName)||t.isContentEditable)return;
  e.preventDefault();qxSetFx(!QX_FX);
});
function qxSetFx(on){QX_FX=on;store.set("pfr_fx",on);document.body.classList.toggle("nofx",!on);$("fxBtn").setAttribute("aria-pressed",on)}
{const b=document.createElement("button");b.className="ghost";b.id="fxBtn";b.title="Colour the numbers and each person's name (H)";b.innerHTML="Colours <kbd>H</kbd>";
 b.onclick=()=>qxSetFx(!QX_FX);$("focusBtn").before(b)}
qxSetFx(QX_FX);
{const th=document.createElement("p");th.className="touchhint tiny";th.textContent="Long-press a choice to cross it out.";$("keyhint").after(th)}
{const kh=$("keyhint"), sp=document.createElement("span");sp.innerHTML="<kbd>Shift</kbd>+<kbd>1</kbd> cross out";kh.children[0].after(sp);
 const sp2=document.createElement("span");sp2.innerHTML="<kbd>H</kbd> colours";kh.querySelector("span:nth-last-child(2)").before(sp2)}

/* render: pull the call out, colour the facts, restore strikes, pick the layout */
{const f=renderQ;renderQ=function(){
  f();
  const q=Q[cur];if(!q)return;
  const call=q.y==="mcq"?qxCall(q.q):null, cEl=$("qcall");
  if(call){cEl.hidden=false;cEl.innerHTML=escL(call.call);$("qstem").innerHTML=escL(call.facts)}else{cEl.hidden=true;cEl.innerHTML=""}
  const names=qxNames([q.q||"",...(q.st||[])].join("\n"));
  qxPaint(cEl,names);qxPaint($("qstem"),names);qxPaint($("qstmts"),names);
  const meta=/\b(?:both|all|none|neither|either)\b/i;
  $("qchoices").querySelectorAll(".choice > span:nth-child(2)").forEach(sp=>qxPaint(sp,names,{nums:false,letters:!meta.test(sp.textContent)}));
  qxApplyStrike();
  const len=(q.q||"").length+(q.st||[]).join("").length;
  $("quiz").classList.toggle("split",len>=360);document.body.classList.toggle("qsplit",len>=360);
}}
