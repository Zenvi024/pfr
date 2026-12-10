// Render the summary sheets and the finals codal sheet to PDF (long bond, fitted to one page each) for the sheet viewer's "PDF" link.
// Usage: NODE_PATH=$(npm root -g) node app/sheets_pdf.js build/site.html   -> build/sheets/<section>.pdf + all.pdf
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{
  const page=path.resolve(process.argv[2]||'build/site.html'),out=path.join(path.dirname(page),'sheets');fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{});const p=await b.newPage();
  await p.goto('file://'+page);await p.evaluate(()=>document.fonts.ready);await p.emulateMedia({media:'print'});
  const ids=await p.evaluate(()=>SECS.map(s=>s.id));const log=[];
  for(const id of [...ids,'all']){
    const r=await p.evaluate(([id,ids])=>{const res=prepSheets(id==='all'?ids:[id],'8.5in 13in',false,'one');document.body.classList.add('printing');return res},[id,ids]);
    await p.pdf({path:path.join(out,id+'.pdf'),preferCSSPageSize:true,printBackground:true});
    if(id!=='all')log.push(`${id}: ${r[0].pt}pt${r[0].cut.length?' (left out: '+r[0].cut.join('; ')+')':''}${r[0].pages>1?' '+r[0].pages+' pages':''}`);
  }
  // the finals codal sheet (app/provsheet.py): about five pages, two columns
  const f=await p.evaluate(()=>{const r=prepProv('8.5in 13in',false);document.body.classList.add('printing');return r});
  await p.pdf({path:path.join(out,'codal.pdf'),preferCSSPageSize:true,printBackground:true});
  log.push(`codal sheet: ${f.pt}pt, ${f.pages} pages (estimate)`);
  console.log(log.join('\n'));await b.close();
})();
