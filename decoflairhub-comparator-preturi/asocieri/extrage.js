// extrage asocierile (cross-selling + familii) din aplicația INTERN, ca JSON
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,html,out]=process.argv;const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+html+'#decizie-finala');await p.waitForSelector('#fdColSum .fc',{timeout:90000});await p.waitForTimeout(2000);
const r=await p.evaluate(()=>asocData());
fs.writeFileSync(out,JSON.stringify(r));console.log(r.rec.length,'produse',r.fam.map(g=>g.n+':'+g.L.length).join(', '));await b.close()})();
