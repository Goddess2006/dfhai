const { chromium } = require('playwright');
const fs=require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', locale:'ro-RO'});
  const out={};
  for (const q of process.argv.slice(2)) {
    for (let pg=1; pg<=4; pg++) {
      const u='https://www.dedeman.ro/ro/catalogsearch/result/v2?q='+encodeURIComponent(q)+'&per_page=72&order=score&page='+pg;
      try { await p.goto(u,{waitUntil:'domcontentloaded',timeout:45000}); await p.waitForTimeout(5000);} catch(e){console.log('ERR',q);break;}
      const items = await p.evaluate(()=>{
        const res=[];
        document.querySelectorAll('a[href*="/ro/"][href*="/p/"]').forEach(a=>{
          const t=a.innerText.trim(); if(t.length>15) res.push({name:t,href:a.href});
        });
        return res;});
      const text = await p.evaluate(()=>document.body.innerText);
      const lines=text.split('\n').map(s=>s.trim()).filter(Boolean);
      let n=0;
      for(let i=0;i<lines.length-1;i++){
        if(/^\d[\d.,]* lei$/.test(lines[i+1]) && lines[i].length>15 && !/lei/.test(lines[i])){
          const k=lines[i]; if(!out[k]){out[k]={name:k,price:lines[i+1],q,href:(items.find(x=>x.name.includes(k.slice(0,30)))||{}).href||''};n++;}
        }
      }
      console.log(q,pg,n);
      if(n===0) break;
    }
  }
  fs.writeFileSync('dedeman.json',JSON.stringify(Object.values(out),null,1));
  await b.close();
})();
