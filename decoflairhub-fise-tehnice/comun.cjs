// Elementele comune ale seriei: fonturi, sigle, rânduri de tabel, export PDF.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const D=__dirname,A=f=>pathToFileURL(path.join(D,'assets',f)).href;
// ® ca exponent; spații care nu se rup la unități și la numele produselor
const t=s=>s.replace(/ADEFIX® PLUS/g,'ADEFIX®\u00a0PLUS').replace(/(\d) (cm|mm|°C|%|kg|de ore)/g,'$1\u00a0$2').replace(/®/g,'<sup>®</sup>');
const img=(f,alt,css='')=>`<img src="${A(f+'.svg')}" alt="${alt}" style="${css}">`;
const face=(n,f,w,r)=>`@font-face{font-family:'${n}';font-weight:${w};src:url('${A('fonturi/'+f)}');${r?'unicode-range:'+r:''}}`;
const EXT='U+100-2AF';
const FONT=[face('Heros','texgyreheros-regular.ttf',400),face('Heros','texgyreheros-bold.ttf',700),
 ...[['Light','inter-tight',300],['Titlu','libre-caslon-display',400],['Mont','montserrat',400]].flatMap(([n,f,w])=>[face(n,`${f}-latin-${w}-normal.woff2`,400),face(n,`${f}-latin-ext-${w}-normal.woff2`,400,EXT)]),
 face('Sigla','LiberationSerif-Regular.ttf',400)].join('');
const BAZA=FONT+`@page{size:595.276pt 841.89pt;margin:0}*{box-sizing:border-box}html,body{margin:0;padding:0;color:#000;-webkit-print-color-adjust:exact}
 a{color:inherit;text-decoration:none}h1,h2,h3,p,ul,table{margin:0;padding:0;font-weight:inherit;font-size:inherit}img{display:block}
 .pag{position:relative;width:595.276pt;height:841.89pt;overflow:hidden;break-after:page}.pag:last-child{break-after:auto}.abs{position:absolute}
 sup{font-size:.59em;line-height:0;vertical-align:baseline;position:relative;top:-.42em}
 .df{display:flex;align-items:center;gap:.28em;font-family:Sigla;line-height:.9;letter-spacing:-.055em;color:#362d25;white-space:nowrap}
 .df img{height:1.42em;width:1.7em}.df b{font-weight:400;color:#88643a}.df small{display:block;font:700 .27em/1 Heros;letter-spacing:.25em;margin-top:.55em}`;
const SITE='https://decoflairhub.ro/',TEL='<a href="tel:+40765740280">0765 740 280</a>',MAIL='<a href="mailto:office@decoflair.ro">office@decoflair.ro</a>',WEB=`<a href="${SITE}">decoflairhub.ro</a>`;
const df=pt=>`<a class="df" href="${SITE}" aria-label="Deco&amp;Flair Hub" style="font-size:${pt}pt">${img('simbol-decoflair','')}<span>Deco<b>&amp;</b>Flair<small>HUB</small></span></a>`;

const CSSM=` body{font:8pt/12pt Light}.fundal{position:absolute;inset:0;width:595.276pt;height:841.89pt}
 .raze{border-collapse:collapse;width:101.5pt}.raze td,.raze th{padding:0;height:12pt;line-height:12pt;font-weight:400;text-align:left;white-space:nowrap}.raze td+td,.raze th+th{text-align:right}
 .vh{position:absolute;opacity:0;font-size:1pt}.nota{font:700 7pt/8.4pt Heros}
 .pasi{list-style:none}.pasi li{position:relative;padding-left:6.2pt}.pasi li:before{content:'';position:absolute;left:.6pt;top:4.6pt;width:3.2pt;height:3.2pt;background:#000}`;
const banda=(s,x='')=>`<h2 class="banda" style="${x}">${s}</h2>`;
const rand=(ic,alt,et,html,x='')=>`<div class="rand ${x}"><div class="ic">${ic?img(ic,''):''}</div>${et?`<h3>${et}</h3>`:''}<div class="tx">${html}</div></div>`;
const valori=(a,b,c,u,ex='')=>`<div class="val"><span>Cornișe, brâuri</span><span>≈ ${a}${u}</span><span>Plinte</span><span>≈ ${c}${u}</span><span style="grid-column:1">Panouri de perete</span><span>≈ ${b}${u}</span>${ex}</div>`;
const mini=(r,s='')=>`<table class="mini"><tbody>${r.map(([n,v])=>`<tr><td>${n}</td><td>${v}\u00a0cm</td></tr>`).join('')}</tbody></table>`;
const subsol=(n,tot=3,data='02-2026')=>`<footer>${df(12)}<span class="fc">Distribuitor în România · ${WEB}</span><span>Fișă tehnică · ${data} · <b>${n}/${tot}</b></span></footer>`;
const M3='\u00a0kg/m<sup>3</sup>';
const CSSF=` body{font:9pt/12.4pt Heros}.pag{padding:28.35pt 28.35pt 0}
 .banda{position:relative;height:34pt;background:var(--c,#7c7173);color:#fff;font:700 11pt/34pt Heros;text-align:center;letter-spacing:.02em}
 .rand{display:grid;grid-template-columns:55pt 116.2pt 1fr;align-items:center;min-height:48pt;border-bottom:.7pt solid #000;padding:3pt 6pt 3pt 0}.p2 .rand{padding-top:10pt;padding-bottom:10pt}.rand.lat{grid-template-columns:55pt 1fr}.rand.fin{border-bottom:0}
 .ic img{width:41.2pt;height:42.5pt;margin-left:5.2pt}.rand h3,h3{font-weight:700}.tx p+p{margin-top:4pt}
 .val{display:grid;grid-template-columns:92pt 70pt 38pt 70pt 1fr;row-gap:5pt;align-items:center}
 .mini{border-collapse:collapse;font-size:8pt;line-height:10.5pt}.mini td{padding:0 0 0 0}.mini td+td{text-align:right;padding-left:14pt}
 .col{columns:2;column-gap:22pt;padding:9pt 4pt 0;text-align:left;font-size:8.6pt;line-height:11.7pt}.col p{break-inside:avoid;margin-bottom:6pt}
 .ad{border-collapse:collapse;width:100%;text-align:center;font-weight:700;table-layout:fixed}.ad th,.ad td{padding:6pt 3pt;border-bottom:.7pt solid #000;font-weight:700}.ad .g{background:var(--g,#d8d3d4)}.ad tr>:first-child{text-align:left;padding-left:4pt}.ad .pct{font-size:12pt;line-height:12pt}
 footer{position:absolute;left:28.35pt;right:28.35pt;top:806pt;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;font-size:7pt;line-height:10pt}footer>:last-child{text-align:right}`;
const sigle=` <div class="abs" style="left:28.35pt;right:28.35pt;top:642pt;height:90pt">
  <div class="abs" style="left:0;top:0">${img('made-in-belgium','Made in Belgium','width:111pt;height:75.9pt')}<p style="font:8pt/10pt Mont;width:111pt;text-align:center;white-space:nowrap">cu energie 100% verde</p></div>
  ${img('lrqa','Certificat LRQA ISO 9001, ISO 14001','position:absolute;left:160pt;top:7pt;width:72pt;height:77.3pt')}
  <p class="abs" style="right:88pt;top:37pt;text-align:right;font:8pt/11pt Light;letter-spacing:.02em;white-space:nowrap"><b style="font:700 8pt/11pt Heros">Producător: NMC SA / AG</b><br>Gert-Noël-Straße - B - 4731 Eynatten<br><b style="font:700 8pt/11pt Heros">T</b> <a href="tel:+3287858500">+32 87 85 85 00</a> - <a href="mailto:info@nmc.eu">info@nmc.eu</a><br><b style="font:700 8pt/11pt Heros"><a href="https://noel-marquet.com">noel-marquet.com</a></b></p>
  ${img('nmc','NMC','position:absolute;right:-1.4pt;top:38pt;width:75pt;height:47pt')}</div>
 <div class="abs" style="left:28.35pt;right:28.35pt;top:744pt;height:50pt;border-top:.7pt solid #000;padding-top:11pt;display:flex;justify-content:space-between;align-items:center">${df(24)}
  <p style="text-align:right;font:8pt/11pt Light;letter-spacing:.02em"><b style="font:700 8pt/11pt Heros">Distribuitor în România: Deco &amp; Flair Hub SRL</b><br><b style="font:700 8pt/11pt Heros">T</b> ${TEL} - ${MAIL}<br><b style="font:700 8pt/11pt Heros">${WEB}</b></p></div>
`;
async function scrie(OUT){const b=await chromium.launch();
 for(const [n,h] of Object.entries(OUT)){const f=path.join(D,'.'+n+'.html');fs.writeFileSync(f,h);const p=await b.newPage();await p.goto(pathToFileURL(f).href);await p.evaluate(()=>document.fonts.ready);
  // raport: marginea de jos a conținutului pe fiecare pagină, în pt
  console.log(n,JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('.pag')].map(s=>{const o=s.getBoundingClientRect(),F=s.querySelector('footer');return Math.max(0,...[...s.children].filter(e=>e!==F&&getComputedStyle(e).position!=='absolute').map(e=>e.getBoundingClientRect().bottom-o.top))*.75|0}))));
  await p.pdf({path:path.join(D,'livrare',n+'.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});await p.close();fs.unlinkSync(f)}
 await b.close()}
module.exports={A,t,img,BAZA,SITE,TEL,MAIL,WEB,df,CSSM,CSSF,banda,rand,valori,mini,subsol,M3,sigle,scrie};
