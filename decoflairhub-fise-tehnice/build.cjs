// Generează cele două PDF-uri românești. Rulare: node build.cjs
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

/* ───────── 1. Manual de montaj, capitolul 6 ───────── */
const RAZE=[['Z10',20],['Z1220',165],['Z1240',155],['Z15',155],['Z16',165],['Z19',250],['WD2',20],['Z13',70],['Z1360',20],['FD2',20],['FD2S',20],['FL1',20],['FL2',20],['FT2',20],['Allegrettino',20],['Allegretto',20],['Calando',20],['Canelé S',20],['Canelé L',20],['Canelé XL',20],['Dorique',20]];
const PERETE=[['WD2',100],['Z10',30],['Z13',90],['Z1360',60],['FL1',110],['FL2',140],['FT2',100]];
const tabel=(r,x='')=>`<table class="raze ${x}"><thead><tr><th scope="col"><span class="vh">Profil</span></th><th scope="col">Rază min.</th></tr></thead><tbody>${r.map(([n,v])=>`<tr><td>${n} FLEX</td><td>${v}\u00a0cm</td></tr>`).join('')}</tbody></table>`;
const PASI=['Montați profilele cu ADEFIX® PLUS (vezi CONSUMUL DE ADEZIV).','Finisați rostul de adeziv cu adeziv ADEFIX®.',
 'La pereții curbați spre interiorul încăperii (convecși), teșiți cu cutterul spatele profilului, spre muchie (adânciți crestătura de pe spate). Astfel, profilul se așază mai bine.',
 'Pe cât posibil, faceți îmbinarea cu profilul standard ARSTYL®/ WALLSTYL® (de ex. Z19 Flex cu Z19) într-un colț al încăperii. Panourile de perete ARSTYL® se potrivesc cu panourile FLEX numai pe lungime, nu și pe lățime.',
 'În timpul montajului, fixați profilele cu cuie sau șuruburi până la uscarea adezivului de montaj ADEFIX® PLUS (aproximativ 24 de ore).',
 'Pentru pașii următori, consultați capitolul CORNIȘE.'];
const manual=`<!doctype html><html lang="ro"><head><meta charset="utf-8"><title>Elemente flexibile ARSTYL® FLEX și WALLSTYL® FLEX · Manual de montaj · NOËL & MARQUET</title><style>${BAZA}
 body{font:8pt/12pt Light}.fundal{position:absolute;inset:0;width:595.276pt;height:841.89pt}
 .raze{border-collapse:collapse;width:101.5pt}.raze td,.raze th{padding:0;height:12pt;line-height:12pt;font-weight:400;text-align:left;white-space:nowrap}.raze td+td,.raze th+th{text-align:right}
 .vh{position:absolute;opacity:0;font-size:1pt}.nota{font:700 7pt/8.4pt Heros}
 .pasi{list-style:none}.pasi li{position:relative;padding-left:6.2pt}.pasi li:before{content:'';position:absolute;left:.6pt;top:4.6pt;width:3.2pt;height:3.2pt;background:#000}</style></head><body>
<section class="pag" style="background:#f5edea"><img class="fundal" src="${A('manual-fundal-1.svg')}" alt="NOËL &amp; MARQUET Design Elements. Coloană decorată cu profile flexibile curbate. Capitolul 6, ediția 01·2026">
 <h1 class="abs" style="left:0;right:0;top:693pt;text-align:center;font:33pt/44pt Titlu">Elemente flexibile</h1>
 <p class="abs" style="left:0;right:0;top:758.5pt;text-align:center;font:11pt/14pt Light">Manual de montaj</p>
 <div class="abs" style="left:56.7pt;top:802pt">${df(16)}</div>
 <p class="abs" style="right:56.7pt;top:803.6pt;text-align:right;font:7.4pt/10.4pt Light">Distribuitor în România<br>${WEB} · ${TEL}</p></section>
<section class="pag"><img class="fundal" src="${A('manual-fundal-2.svg')}" alt="ARSTYL® FLEX, WALLSTYL® FLEX. Scheme cu raza minimă de curbură la cornișe, panouri și arcade; recepție curbă placată cu panouri flexibile">
 <h2 class="abs" style="left:290.6pt;top:85pt;font:700 10pt/12pt Heros">RAZA DE CURBURĂ</h2>
 <div class="abs" style="left:290.6pt;top:109.6pt">${tabel(RAZE)}</div>
 <p class="abs nota" style="left:401.4pt;top:355pt">Razele sunt valabile pentru montaj<br>pe tavan, perete și pardoseală.</p>
 <div class="abs" style="left:290.6pt;top:398.4pt">${tabel(PERETE)}</div>
 <p class="abs nota" style="left:401.4pt;top:467.6pt;width:146pt">Razele sunt valabile pentru montaj pe perete, de exemplu în jurul unui gol de trecere, al unei uși sau al unei ferestre rotunde (ochi-de-bou).</p>
 <ul class="abs pasi" style="left:290.6pt;top:521pt;width:250pt;line-height:11.6pt">${PASI.map(p=>`<li>${t(p)}</li>`).join('')}</ul>
 <p class="abs" style="left:301.3pt;top:733pt;width:228pt;font:700 8pt/12pt Heros">${t('Păstrați profilele ARSTYL® FLEX/WALLSTYL® FLEX la cald până la montaj (așezați-le pe un radiator sau încălziți-le cu un uscător de păr).')}</p>
 <p class="abs" style="left:84pt;top:810.4pt;font:6.6pt/9pt Light">Distribuitor în România: Deco&amp;Flair Hub · ${WEB}<br>Traducere din limba engleză a ediției 01·2026</p>
 <p class="abs" style="right:56.7pt;top:814.3pt;font:8pt/12pt Light">Manual de montaj | Profile flexibile</p></section></body></html>`;

/* ───────── 2. Fișa tehnică ───────── */
const banda=(s,x='')=>`<h2 class="banda" style="${x}">${s}</h2>`;
const rand=(ic,alt,et,html,x='')=>`<div class="rand ${x}"><div class="ic">${ic?img(ic,''):''}</div>${et?`<h3>${et}</h3>`:''}<div class="tx">${html}</div></div>`;
const valori=(a,b,c,u,ex='')=>`<div class="val"><span>Cornișe, brâuri</span><span>≈ ${a}${u}</span><span>Plinte</span><span>≈ ${c}${u}</span><span style="grid-column:1">Panouri de perete</span><span>≈ ${b}${u}</span>${ex}</div>`;
const mini=(r,s='')=>`<table class="mini"><tbody>${r.map(([n,v])=>`<tr><td>${n}</td><td>${v}\u00a0cm</td></tr>`).join('')}</tbody></table>`;
const subsol=n=>`<footer>${df(12)}<span class="fc">Distribuitor în România · ${WEB}</span><span>Fișă tehnică · 02-2026 · <b>${n}/3</b></span></footer>`;
const M3='\u00a0kg/m<sup>3</sup>';
const fisa=`<!doctype html><html lang="ro"><head><meta charset="utf-8"><title>ARSTYL® FLEX și WALLSTYL® FLEX · Fișă tehnică · NOËL & MARQUET</title><style>${BAZA}
 body{font:9pt/12.4pt Heros}.pag{padding:28.35pt 28.35pt 0}
 .banda{position:relative;height:34pt;background:#7c7173;color:#fff;font:700 11pt/34pt Heros;text-align:center;letter-spacing:.02em}
 .rand{display:grid;grid-template-columns:55pt 116.2pt 1fr;align-items:center;min-height:48pt;border-bottom:.7pt solid #000;padding:3pt 6pt 3pt 0}.p2 .rand{padding-top:10pt;padding-bottom:10pt}.rand.lat{grid-template-columns:55pt 1fr}.rand.fin{border-bottom:0}
 .ic img{width:41.2pt;height:42.5pt;margin-left:5.2pt}.rand h3,h3{font-weight:700}.tx p+p{margin-top:4pt}
 .val{display:grid;grid-template-columns:92pt 70pt 38pt 70pt 1fr;row-gap:5pt;align-items:center}
 .mini{border-collapse:collapse;font-size:8pt;line-height:10.5pt}.mini td{padding:0 0 0 0}.mini td+td{text-align:right;padding-left:14pt}
 .col{columns:2;column-gap:22pt;padding:9pt 4pt 0;text-align:left;font-size:8.6pt;line-height:11.7pt}.col p{break-inside:avoid;margin-bottom:6pt}
 .ad{border-collapse:collapse;width:100%;text-align:center;font-weight:700;table-layout:fixed}.ad th,.ad td{padding:6pt 3pt;border-bottom:.7pt solid #000;font-weight:700}.ad .g{background:#d8d3d4}.ad tr>:first-child{text-align:left;padding-left:4pt}.ad .pct{font-size:12pt;line-height:12pt}
 footer{position:absolute;left:28.35pt;right:28.35pt;top:806pt;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;font-size:7pt;line-height:10pt}footer>:last-child{text-align:right}</style></head><body>
<section class="pag">
 <h1 style="height:121.2pt">${img('tds-antet','NOËL &amp; MARQUET Design Elements. ARSTYL® FLEX, WALLSTYL® FLEX','width:540pt;height:124pt;margin-left:-.35pt')}</h1>
 ${banda('CARACTERISTICI','z-index:1')}
 ${rand('ic-profil','','','Cornișe, brâuri, plinte și panouri de perete din spumă poliuretanică (PU) flexibilă, pentru interior','lat')}
 ${rand('ic-lupa','','','Tehnica de fabricație garantează reproducerea exactă a modelului','lat')}
 ${rand('ic-pensula','','','Grund acrilic alb mat, gata de vopsit','lat')}
 ${rand('ic-lipire','','','Suprafețe de lipire înclinate și frezate, pentru o aderență mai bună a adezivului','lat fin')}
 ${banda('INFORMAȚII TEHNICE','margin-top:10pt')}
 ${rand('ic-material','','Material','Spumă poliuretanică flexibilă de înaltă densitate, de culoare galbenă')}
 ${rand('ic-densitate','','Densitate',valori(375,350,500,M3))}
 ${rand('ic-duritate','','Duritatea suprafeței',valori(60,70,75,'','<span style="grid-column:5;grid-row:1/3;text-align:center">Shore A<br>DIN 53505/<br>ISO 868</span>'))}
 ${rand('ic-termometru','','Rezistență la temperatură',t('Max. +70 °C'))}
 ${rand('ic-cov','','COV<br><span style="font-weight:400">(compuși organici volatili)</span>','<div style="display:grid;grid-template-columns:92pt 1fr"><span>A+</span><span>Conform reglementărilor franceze</span></div>')}
 ${rand('ic-toxic','','Toxicitate','Produse „netoxice”')}
 ${rand('ic-deseuri','','Tratarea deșeurilor','Ca deșeurile menajere','fin')}
 ${subsol(1)}</section>
<section class="pag p2">
 ${banda('UTILIZARE')}
 <div class="rand" style="grid-template-columns:55pt 1fr;align-items:start;padding:14pt 0 14pt"><div class="ic" style="padding-top:96pt">${img('ic-raza','')}<h3 style="margin:4pt 0 0 5pt;width:41pt;text-align:center">Rază</h3></div>
  <div style="display:grid;grid-template-columns:112pt 200pt 1fr;column-gap:12pt">
   <div><h3>Tavan și pardoseală</h3><p style="margin:3pt 0 3pt;font-size:8pt">Rază minimă</p>
    ${mini([['Z10 FLEX',20],['Z13 FLEX',70],['Z15 FLEX',155],['Z16 FLEX',165],['Z19 FLEX',250],['Z1220 FLEX',165],['Z1240 FLEX',155],['FL1 FLEX',20],['FL2 FLEX',20],['FD2 FLEX',20],['FD2S FLEX',20],['FT2 FLEX',20],['WD2 FLEX',20]]).replace('class="mini"','class="mini" style="width:104pt"')}
    <div style="height:14pt"></div>${mini([['Canelé S FLEX*',20],['Canelé L FLEX*',20],['Canelé XL FLEX',20],['Dorique FLEX',20],['Allegretto FLEX',20],['Calando FLEX',20],['Allegrettino FLEX',20]]).replace('class="mini"','class="mini" style="width:104pt"')}</div>
   <div>${img('sch-cornise','Scheme: raza minimă la cornișe și brâuri, curbură concavă și convexă','height:130pt;width:76.3pt;margin:2pt auto 0')}${img('sch-panouri','Scheme: raza minimă la panouri de perete, curbură concavă și convexă','width:146pt;height:142.8pt;margin:6pt auto 0')}</div>
   <div><h3>Perete</h3>${img('sch-perete','Schemă: raza minimă la o arcadă','width:88pt;height:81.5pt;margin:8pt auto 10pt')}
    <p style="font-size:7.6pt;line-height:10pt">Razele minime pentru arcade, uși și alte goluri se găsesc în manualul de montaj, capitolul 6, Elemente flexibile.</p>
    <p style="background:#c5c6c6;padding:6pt 7pt;margin-top:12pt;font-size:8pt;line-height:10.6pt">Aceste informații au exclusiv caracter orientativ.</p>
    <p style="margin-top:12pt;font-size:7.2pt;line-height:9.4pt">${t('* Dimensiunile produselor noastre flex sunt supuse toleranțelor de producție de ± 5 % la înălțime și lățime și de ± 30 mm la lungime.')}</p></div></div></div>
 ${rand('','','Suprafețe de montaj',`<p><b>Suprafețe adecvate:</b> suprafețe interioare gletuite cu ipsos sau tapetate, ipsos acoperit cu un strat de finisaj. Suprafețele trebuie să fie curate, uscate, fără praf, degresate și plane; șlefuiți-le dacă este necesar.</p><p><b>Suprafețe neadecvate:</b> tencuielile, tencuielile de finisaj, straturile cu aspect de tencuială, vopselele pe bază de var, argilă și cazeină, precum și orice tip de ceară.</p><p>Nu montați pe un suport umed, în condiții de uscare forțată sau la temperaturi excepțional de ridicate.</p>`)}
 ${rand('ic-fierastrau','','Unelte',t('Fierăstrău ARSTYL® și cutie de tăiat la unghi NOËL & MARQUET sau fierăstrău circular pentru tăieri la unghi').replace('&','&amp;'))}
 ${rand('ic-montaj','','Temperatura de montaj',`<p>${t('Între +15 °C și +25 °C')}</p><p>${t('Păstrați profilele la temperatura camerei timp de 24 de ore înainte de montaj (temperatură între +18 °C și +22 °C, umiditate relativă între 45 % și 65 %).')}</p>`)}
 ${rand('ic-finisaj','','Finisaje','<p>Vopsele fără solvenți (de ex. vopsele de dispersie, lacuri acrilice etc.). Se recomandă o probă de vopsire. Respectați indicațiile producătorului vopselei.</p><p>Nu folosiți vopsele pe bază de var, vopsele silicatice, vopsele pe bază de emulsie de rășină siliconică și nici amestecuri ale acestora.</p>')}
 ${rand('ic-depozit','','Condiții de depozitare',t('Temperatura de depozitare necesară: între +10 °C și +25 °C. Umiditate relativă: între 45 % și 65 %. Depozitați produsele pe orizontală, ferite de soare și de umiditate. Protejați-le de îngheț.'),'fin')}
 ${subsol(2)}</section>
<section class="pag">
 ${banda('ADEZIVI')}
 <table class="ad"><colgroup><col style="width:33%"><col><col><col><col><col></colgroup><thead><tr><td></td><th class="g" colspan="2" scope="colgroup">Lipire</th><th colspan="2" scope="colgroup">Îmbinări cap la cap<br>și la colț</th><th class="g" scope="colgroup">Chituire</th></tr>
 <tr><td></td><th class="g">${t('ADEFIX®')}</th><th class="g">${t('ADEFIX® PLUS')}</th><th>${t('ADEFIX®')}</th><th>${t('ADEFIX® PLUS')}</th><th class="g">${t('ADEFIX®')}</th></tr></thead>
 <tbody><tr><th scope="row">ELEMENTE FLEXIBILE</th><td class="g"></td><td class="g pct">•</td><td></td><td class="pct">•</td><td class="g pct">•</td></tr></tbody></table>
 <div class="col">${[ '<b>Lățimea rosturilor:</b> 3 mm','Pentru montajul pe suprafețe neabsorbante, folosiți ADEFIX® PLUS.','ADEFIX® PLUS nu poate fi șlefuit sau vopsit și trebuie finisat cu ADEFIX®.','Instrucțiunile de montaj trebuie respectate.','În timpul montajului, fixați elementele cu cuie sau șuruburi până la uscarea adezivului de montaj ADEFIX® PLUS (aproximativ 24 de ore).','<b>Produse de curățare</b><br>ADEFIX®: apă<br>ADEFIX® PLUS: terebentină<br>După uscare: mecanic'].map(p=>`<p>${t(p)}</p>`).join('')}</div>
 ${banda('OBSERVAȚII IMPORTANTE','margin-top:17pt')}
 <div class="col">${['Elementele au rol strict decorativ, fără nicio funcție structurală. Nu sunt proiectate să suporte sarcini și trebuie separate prin rosturi flexibile de elementele care pot transmite eforturi sau mișcări.','Proprietățile fizice ale produselor și ale suprafețelor de montaj determină coeficienți naturali de dilatare diferiți. Din acest motiv, rostul și adezivul se pot mișca, iar îmbinarea poate deveni vizibilă. Acest fapt nu constituie motiv de reclamație.','Manipulați produsele cu grijă. O presiune excesivă le poate deteriora sau rupe, iar ruperea poate proiecta fragmente.','Dimensiunile profilelor noastre sunt supuse toleranțelor de producție: ± 5 % la înălțime și lățime, ± 5 mm la lungime.'].map(p=>`<p>${t(p)}</p>`).join('')}</div>
 ${banda('INFORMAȚII JURIDICE','margin-top:17pt')}
 <div class="col">${['Prezenta fișă tehnică a fost întocmită în conformitate cu nivelul actual al cunoștințelor noastre. Ne rezervăm dreptul de a aduce modificări fără notificare prealabilă.','În lipsa unui acord scris contrar, studiile, descrierile, avizele, recomandările și celelalte documente tehnice ale noastre privind funcționalitatea, comportamentul sau performanța produselor au doar caracter orientativ. Ele se referă la utilizarea obișnuită a produselor, în condiții normale de aplicare, utilizare și climă (regiuni europene cu climă moderată), sau la condițiile indicate nouă în scris de clienți.','Cu excepția cazurilor de fraudă sau de neglijență gravă din partea noastră, aceste studii, recomandări și alte documente tehnice nu ne angajează răspunderea.','Clientului îi revine responsabilitatea de a verifica dacă produsele sunt adecvate utilizării prevăzute.'].map(p=>`<p>${t(p)}</p>`).join('')}</div>
 <div class="abs" style="left:28.35pt;right:28.35pt;top:642pt;height:90pt">
  <div class="abs" style="left:0;top:0">${img('made-in-belgium','Made in Belgium','width:111pt;height:75.9pt')}<p style="font:8pt/10pt Mont;width:111pt;text-align:center;white-space:nowrap">cu energie 100% verde</p></div>
  ${img('lrqa','Certificat LRQA ISO 9001, ISO 14001','position:absolute;left:160pt;top:7pt;width:72pt;height:77.3pt')}
  <p class="abs" style="right:88pt;top:37pt;text-align:right;font:8pt/11pt Light;letter-spacing:.02em;white-space:nowrap"><b style="font:700 8pt/11pt Heros">Producător: NMC SA / AG</b><br>Gert-Noël-Straße - B - 4731 Eynatten<br><b style="font:700 8pt/11pt Heros">T</b> <a href="tel:+3287858500">+32 87 85 85 00</a> - <a href="mailto:info@nmc.eu">info@nmc.eu</a><br><b style="font:700 8pt/11pt Heros"><a href="https://noel-marquet.com">noel-marquet.com</a></b></p>
  ${img('nmc','NMC','position:absolute;right:-1.4pt;top:38pt;width:75pt;height:47pt')}</div>
 <div class="abs" style="left:28.35pt;right:28.35pt;top:744pt;height:50pt;border-top:.7pt solid #000;padding-top:11pt;display:flex;justify-content:space-between;align-items:center">${df(24)}
  <p style="text-align:right;font:8pt/11pt Light;letter-spacing:.02em"><b style="font:700 8pt/11pt Heros">Distribuitor în România: Deco &amp; Flair Hub SRL</b><br><b style="font:700 8pt/11pt Heros">T</b> ${TEL} - ${MAIL}<br><b style="font:700 8pt/11pt Heros">${WEB}</b></p></div>
 <footer style="grid-template-columns:1fr auto"><span>Traducere în limba română a fișei tehnice originale (EN/DE/FR/NL), ediția 02-2026</span><span>Fișă tehnică · 02-2026 · <b>3/3</b></span></footer></section></body></html>`;

const OUT={'manual-montaj-elemente-flexibile-arstyl-wallstyl-flex-noel-marquet-ro':manual,'fisa-tehnica-arstyl-flex-wallstyl-flex-noel-marquet-ro':fisa};
(async()=>{const b=await chromium.launch();
 for(const [n,h] of Object.entries(OUT)){const f=path.join(D,'.'+n+'.html');fs.writeFileSync(f,h);const p=await b.newPage();await p.goto(pathToFileURL(f).href);await p.evaluate(()=>document.fonts.ready);
  console.log(n,await p.evaluate(()=>[...document.querySelectorAll('.pag')].map(s=>{const o=s.getBoundingClientRect(),F=s.querySelector('footer');return Math.max(...[...s.children].filter(e=>e!==F&&getComputedStyle(e).position!=='absolute').map(e=>e.getBoundingClientRect().bottom-o.top))*.75|0})));
  await p.pdf({path:path.join(D,'livrare',n+'.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});await p.close();fs.unlinkSync(f)}
 await b.close()})();
