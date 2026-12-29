// Compune slide-urile la 941×1672 (densitate 2 → 1882×3344) în tmp/*.out.png
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=__dirname,f=(n,w,s,x)=>`@font-face{font-family:${n};font-weight:${w};font-style:${s};src:url(surse/${x}-latin-ext-${w}-${s}.woff2)}@font-face{font-family:${n};font-weight:${w};font-style:${s};src:url(surse/${x}-latin-${w}-${s}.woff2);unicode-range:U+0000-00FF,U+2000-206F,U+2190-2193}`;
const css=f('Jost',400,'normal','jost')+f('Jost',500,'normal','jost')+f('EBG',400,'italic','eb-garamond')+`
*{margin:0;box-sizing:border-box}body{width:941px;height:1672px;font-family:Jost;color:#3a2f2c;position:relative;overflow:hidden}
.p{height:417px;padding:0 78px;display:flex;flex-direction:column;justify-content:center;background:#eee3e0}.p.x{background:#f8f3ec}
h1{font-weight:400;font-size:92px;line-height:1.1;letter-spacing:-.01em}.c{margin-top:30px;font-size:42px;color:#58403c;display:flex;align-items:center;gap:22px}
img{display:block;width:941px}.s img{position:absolute;inset:0;height:1672px}.t{position:absolute;left:78px;top:76px;color:#3d2426}
.t b{font-weight:500}.t i{font-family:EBG}`;
const S={led:'Profile pentru LED',interior:'Profile de interior',exterior:'Profile de exterior',riflaje:'Riflaje acustice 3D',tapet:'Tapet decorativ'};
const sag='<svg width="50" height="24" fill="none" stroke="#58403c" stroke-width="3"><path d="M0 12h47M36 2l11 10-11 10"/></svg>';
const H={sarbatori:`<div class="s"><img src="tmp/sarbatori.png"><div class="t"><div style="font-size:34px;letter-spacing:.06em">DECO&amp;FLAIR</div>
<i style="display:block;font-size:104px;line-height:.98;margin:26px 0 34px -4px">Ne revedem<br>în ianuarie</i>
<div style="font-size:42px;line-height:1.35"><b>Suntem în vacanță</b><br>19.12.2026 – 10.01.2027</div>
<div style="font-size:37px;line-height:1.32;margin-top:28px">Comenzile plasate în această perioadă<br>vor fi procesate începând cu 11.01.2027.</div>
<i style="display:block;font-size:44px;margin-top:26px">Sărbători cu bucurie!</i></div></div>`};
for(const k in S)H[k]=`<div class="p${k=='exterior'?' x':''}"><h1>${S[k]}</h1><div class="c">Vezi gama ${sag}</div></div><img src="tmp/${k}.png">`;
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:941,height:1672},deviceScaleFactor:2});
await Promise.all(Object.entries(H).map(async([k,h])=>{const t=path.join(D,`_${k}.html`);fs.writeFileSync(t,`<!doctype html><meta charset=utf-8><style>${css}</style>${h}`);
const p=await c.newPage();await p.goto('file://'+t);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:path.join(D,`tmp/${k}.out.png`)});fs.unlinkSync(t)}));await b.close()})();
