// Capturi la momente cheie -> reel/preview/*.jpg   (node preview.cjs 1,3,5)
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const ts=(process.argv[2]||'1,3,5,7,9,12').split(',').map(Number);const out=path.join(__dirname,'reel','preview');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(__dirname,'reel','sarbatori.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(const t of ts){await p.evaluate(t=>setT(t),t);await p.screenshot({path:path.join(out,`s-${t}.jpg`),type:'jpeg',quality:82});}
await b.close();})();
