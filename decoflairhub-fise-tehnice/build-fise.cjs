// Fișele tehnice ARSTYL, WALLSTYL, WALLSTYL finisat negru, NOMASTYL, ADEFIX și ADEFIX PLUS. Rulare: node build-fise.cjs
const {t,img,BAZA,df,CSSF,banda,rand,subsol,M3,sigle,WEB,scrie}=require('./comun.cjs');
const V='\u00a0';
const P=(...a)=>a.map(x=>`<p>${t(x)}</p>`).join('');
const R=(ic,et,tx,x='')=>rand(ic&&'ic-'+ic,'',et,tx.startsWith('<')?tx:t(tx),x);
const L=(ic,tx,x='')=>R(ic,'',tx,'lat '+x);
// valori pe coloane: [denumire, valoare]
const col=(v,un='')=>`<div style="display:flex;justify-content:space-between;align-items:center;gap:8pt">${v.map(([a,b])=>`<span>${a}<br><b style="font-weight:400;display:inline-block;margin-top:3pt">${b}</b></span>`).join('')}${un?`<span style="text-align:center">${un}</span>`:''}</div>`;
const doua=(a,b,w=92)=>`<div style="display:grid;grid-template-columns:${w}pt 1fr;align-items:center"><span>${t(a)}</span><span>${t(b)}</span></div>`;
const SHORE='Shore D<br>DIN 53505/<br>ISO 868';

/* rânduri comune */
const cov=(x='')=>R('cov','COV<br><span style="font-weight:400">(compuși organici volatili)</span>',doua('A+','Conform reglementărilor franceze'),x);
const temp=(v='Max. +70 °C')=>R('termometru','Rezistență la temperatură',v);
const absorb=(v,s)=>R('absorbtie','Absorbția apei',doua(`≈ ${v}${V}% din volum`,s,118));
const toxic=()=>R('toxic','Toxicitate','Produse „netoxice”');
const deseuri=(s,x='fin')=>R('deseuri','Tratarea deșeurilor',s,x);
const suport=(abs='')=>R('suport','Suprafețe de montaj',P('<b>Suprafețe adecvate:</b> suprafețe interioare gletuite cu ipsos sau tapetate, ipsos acoperit cu un strat de finisaj. Suprafețele trebuie să fie curate, uscate, fără praf, degresate'+abs+' și plane; șlefuiți-le dacă este necesar.','<b>Suprafețe neadecvate:</b> tencuielile, tencuielile de finisaj, straturile cu aspect de tencuială, vopselele pe bază de var, argilă și cazeină, precum și orice tip de ceară.','Nu montați pe un suport umed, în condiții de uscare forțată sau la temperaturi excepțional de ridicate.'));
const unelte=m=>R('fierastrau','Unelte',`Fierăstrău ${m}® și cutie de tăiat la unghi NOËL &amp; MARQUET sau fierăstrău circular pentru tăieri la unghi`);
const montaj=()=>R('montaj','Temperatura de montaj',P('Între +15 °C și +25 °C','Păstrați profilele la temperatura camerei timp de 24 de ore înainte de montaj (temperatură între +18 °C și +22 °C, umiditate relativă între 45 % și 65 %).'));
const finisaje=(ic='pensula',x='')=>R(ic,'Finisaje',P('Vopsele fără solvenți (de ex. vopsele de dispersie, lacuri acrilice etc.). Se recomandă o probă de vopsire. Respectați indicațiile producătorului vopselei.','Nu folosiți vopsele pe bază de var, vopsele silicatice, vopsele pe bază de emulsie de rășină siliconică și nici amestecuri ale acestora.'),x);
const depozit=(inghet=true)=>R('depozit','Condiții de depozitare','Temperatura de depozitare necesară: între +10 °C și +25 °C. Umiditate relativă: între 45 % și 65 %. Depozitați produsele pe orizontală, ferite de soare și de umiditate.'+(inghet?' Protejați-le de îngheț.':''),'fin');
const depozitAd=()=>R('depozit','Condiții de depozitare','Temperatura de depozitare necesară: între +5 °C și +25 °C. Păstrați în ambalajul închis, într-un loc răcoros și uscat. Verificați data de expirare de pe ambalaj. Protejați de îngheț.','fin');
const FIZIC='Proprietățile fizice ale produselor și ale suprafețelor de montaj determină coeficienți naturali de dilatare diferiți. Din acest motiv, rostul și adezivul se pot mișca, iar îmbinarea poate deveni vizibilă. Acest fapt nu constituie motiv de reclamație.';
const RESPECTA='Instrucțiunile de montaj trebuie respectate.';
const observatii=(x='')=>banda('OBSERVAȚII IMPORTANTE',x)+`<div class="col">${P('Elementele au rol strict decorativ, fără nicio funcție structurală. Nu sunt proiectate să suporte sarcini și trebuie separate prin rosturi flexibile de elementele care pot transmite eforturi sau mișcări.',FIZIC,'Manipulați produsele cu grijă. O presiune excesivă le poate deteriora sau rupe, iar ruperea poate proiecta fragmente.','Dimensiunile produselor noastre sunt supuse toleranțelor de producție: ± 5 % la înălțime și lățime, ± 5 mm la lungime.')}</div>`;
const juridice=()=>banda('INFORMAȚII JURIDICE','margin-top:17pt')+`<div class="col">${P('Prezenta fișă tehnică a fost întocmită în conformitate cu nivelul actual al cunoștințelor noastre. Ne rezervăm dreptul de a aduce modificări fără notificare prealabilă.','În lipsa unui acord scris contrar, studiile, descrierile, avizele, recomandările și celelalte documente tehnice ale noastre privind funcționalitatea, comportamentul sau performanța produselor au doar caracter orientativ. Ele se referă la utilizarea obișnuită a produselor, în condiții normale de aplicare, utilizare și climă (regiuni europene cu climă moderată), sau la condițiile indicate nouă în scris de clienți.','Cu excepția cazurilor de fraudă sau de neglijență gravă din partea noastră, aceste studii, recomandări și alte documente tehnice nu ne angajează răspunderea.','Clientului îi revine responsabilitatea de a verifica dacă produsele sunt adecvate utilizării prevăzute.')}</div>`;

/* tabelul de adezivi: x = punct în [lipire ADEFIX, lipire PLUS, îmbinări ADEFIX, îmbinări PLUS, chituire] */
const tabel=rows=>{let h='';rows.forEach(([n,...v])=>v.forEach(([dim,m],i)=>{h+=`<tr>${i?'':`<th scope="row" rowspan="${v.length}">${n}</th>`}<td class="dim">${dim}</td>${[...m].map((c,k)=>`<td class="pct${k<2||k>3?' g':''}">${c==='x'?'•':c==='*'?'•<small>*</small>':''}</td>`).join('')}</tr>`}));
 return `<table class="ad"><colgroup><col style="width:29%"><col style="width:9%"><col><col><col><col><col></colgroup><thead><tr><td></td><td></td><th class="g" colspan="2" scope="colgroup">Lipire</th><th colspan="2" scope="colgroup">Îmbinări cap la cap<br>și la colț</th><th class="g" scope="colgroup">Chituire</th></tr>
 <tr><td></td><td></td><th class="g">${t('ADEFIX®')}</th><th class="g">${t('ADEFIX®<br>PLUS')}</th><th>${t('ADEFIX®')}</th><th>${t('ADEFIX®<br>PLUS')}</th><th class="g">${t('ADEFIX®')}</th></tr></thead><tbody>${h}</tbody></table>`};
const DUBLU=[['&lt; 8 cm','x.x.x'],['≥ 8 cm','x..xx']];
const NEABS='Pentru montajul pe suprafețe neabsorbante, folosiți ADEFIX® PLUS.',ROST='<b>Lățimea rosturilor:</b> 3 mm',SLEF='ADEFIX® PLUS nu poate fi șlefuit sau vopsit și trebuie finisat cu ADEFIX®.';
const CURAT='<b>Produse de curățare</b><br>ADEFIX®: apă<br>ADEFIX® PLUS: terebentină<br>După uscare: mecanic';

const fisa=({slug,titlu,antet,alt,c='#7c7173',g='#d8d3d4',data,limbi='EN/DE/FR/NL',pagini,m2='p2'})=>{const n=pagini.length;
 return [slug,`<!doctype html><html lang="ro"><head><meta charset="utf-8"><title>${titlu} · Fișă tehnică · NOËL &amp; MARQUET</title><style>${BAZA}
 ${CSSF}:root{--c:${c};--g:${g}}.ad .dim{padding-left:2pt;padding-right:2pt;white-space:nowrap}.ad tbody th,.ad tbody td{padding-top:3.6pt;padding-bottom:3.6pt}.ad small{font-size:8pt;line-height:0;vertical-align:3pt}.ad tbody th{line-height:11pt}</style></head><body>
${pagini.map((p,i)=>`<section class="pag${i&&i<n-1?' '+m2:''}">${i?'':`<h1 style="height:136.05pt;margin-right:-6pt">${img('antet-'+antet,`NOËL &amp; MARQUET Design Elements. ${alt}`,'width:543pt;height:139.4pt;margin-left:-.35pt')}</h1>`}
${p}
${i<n-1?subsol(i+1,n,data):`${sigle}<footer style="grid-template-columns:1fr auto"><span>Traducere în limba română a fișei tehnice originale (${limbi}), ediția ${data}</span><span>Fișă tehnică · ${data} · <b>${n}/${n}</b></span></footer>`}</section>`).join('\n')}</body></html>`]};
const B1=x=>banda(x,'z-index:1'),B2=x=>banda(x,'margin-top:10pt');

const DOC=[
fisa({slug:'fisa-tehnica-arstyl-noel-marquet-ro',titlu:'ARSTYL®',antet:'arstyl',alt:'ARSTYL®',data:'05-2023',pagini:[
 B1('CARACTERISTICI')+L('element','Elemente de perete, cornișe, brâuri și rozete din spumă poliuretanică (PU), pentru interior')
 +L('lupa','Tehnica de fabricație garantează reproducerea exactă a modelului')+L('pensula','Grund acrilic alb mat, gata de vopsit')
 +L('profil','<div style="display:grid;grid-template-columns:150pt 1fr"><span>Disponibil în variantă flexibilă</span><span>Z1, Z10, Z13, Z15, Z16, Z18, Z19, Z30, Z31, Z32, Z1220, Z1240</span></div>')
 +L('lipire','Suprafețe de lipire înclinate și frezate, pentru o aderență mai bună a adezivului','fin')
 +B2('INFORMAȚII TEHNICE')+R('material','Material','Spumă poliuretanică rigidă de înaltă densitate, de culoare galbenă')
 +R('densitate','Densitate',col([['Panouri de perete',`≈ 250${M3}`],['Cornișe, brâuri',`≈ 200${M3}`],['Rozete',`≈ 160${M3}`]]))
 +R('duritate','Duritatea suprafeței',col([['Panouri de perete','≈ 30'],['Cornișe, brâuri','≈ 25'],['Rozete','≈ 22']]))
 +temp()+R('foc','Rezistență la foc','<div style="display:grid;grid-template-columns:134pt 56pt 1fr;row-gap:5pt;align-items:center;line-height:10.6pt"><span>Cornișe, brâuri</span><span>B-s2, d0</span><span style="font-size:8pt">EN 13501-1:2007, în condiții finale de utilizare, conform Raportului nr. 18817D</span><span>Panouri și plăci de perete</span><span>E</span><span style="font-size:8pt">EN 13501-1:2010</span></div>')+cov('fin'),
 absorb('0,33','Adecvat pentru încăperi umede')+toxic()+deseuri('Ca deșeurile menajere')
 +banda('UTILIZARE','margin-top:10pt')+suport()+unelte('ARSTYL')+montaj()+finisaje('finisaj')+depozit(),
 banda('ADEZIVI')+tabel([['CORNIȘE',...DUBLU],['ILUMINARE INDIRECTĂ',['','.x.xx']],['BRÂURI',...DUBLU],['ROZETE',['','x.x.x']],['PANOURI DE PERETE',['','.x..*']]])
 +`<div class="col" style="padding-top:14pt">${P(ROST,NEABS,'<b>Panouri de perete:</b> zonele de îmbinare cap la cap nu se lipesc și nu se rostuiesc.','* Chituire numai spre tavan sau spre perete. Modelele Liquid și Wave se montează cu distanțiere în cruce pentru plăci ceramice (lățimea minimă a rostului: 1-2 mm).',SLEF,RESPECTA,CURAT)}</div>`+observatii('margin-top:17pt'),
 juridice().replace('margin-top:17pt','')]}),
fisa({slug:'fisa-tehnica-wallstyl-noel-marquet-ro',titlu:'WALLSTYL®',antet:'wallstyl',alt:'WALLSTYL®',c:'#aca9b5',g:'#e5e3e8',data:'01-2026',pagini:[
 B1('CARACTERISTICI')+L('element','Cornișe, brâuri, plinte și panouri de perete din polistiren extrudat (HDPS), pentru interior')+L('pensula','Grund acrilic alb mat, pentru vopsire (cu excepția FL15)')+L('apa','Rezistent la apă')+L('soc','Rezistent la șocuri')+L('reciclare','100% reciclabil','fin')
 +B2('INFORMAȚII TEHNICE')+R('material','Material','Polistiren extrudat de înaltă densitate; spumă omogenă, cu celule fine și închise')
 +R('densitate','Densitate',col([['Cornișe',`≈ 220${M3}`],['Brâuri',`≈ 300${M3}`],['Panouri de perete',`≈ 350${M3}`],['Plinte',`≈ 375${M3}`]]))
 +R('duritate','Duritatea suprafeței',col([['Cornișe','≈ 30'],['Brâuri','≈ 45'],['Panouri de perete','≈ 40'],['Plinte','≈ 50']],SHORE))
 +temp()+R('foc','Rezistență la foc','<div style="display:grid;grid-template-columns:200pt 40pt 1fr;align-items:center"><span>Cornișe, brâuri, profile pentru iluminat, panouri de perete</span><span style="text-align:center">E</span><span>EN 13501-1:2010-01</span></div>')+cov('fin'),
 absorb('0,36','Adecvat pentru încăperi umede')+toxic()+deseuri('Spuma poate fi reciclată în conformitate cu reglementările oficiale locale')
 +banda('UTILIZARE','margin-top:10pt')+suport()+unelte('WALLSTYL')+montaj()+finisaje()+depozit(),
 banda('ADEZIVI')+tabel([['CORNIȘE',...DUBLU],['ILUMINARE INDIRECTĂ',['','.x.xx']],['BRÂURI',...DUBLU],['PLINTE',...DUBLU],['PLINTE DE ACOPERIRE',['','.x.xx']],['PROFILE FLEXIBILE',['','.x.xx']],['PANOURI DE PERETE',['','.x...']]])
 +`<div class="col" style="padding-top:14pt">${P(ROST,NEABS,SLEF,RESPECTA,CURAT)}</div>`+observatii('margin-top:17pt'),
 juridice().replace('margin-top:17pt','')]}),
fisa({slug:'fisa-tehnica-wallstyl-finisat-negru-noel-marquet-ro',titlu:'WALLSTYL® finisat negru (finished black)',antet:'negru',alt:'WALLSTYL® finished black',c:'#000',g:'#c5c6c6',data:'05-2023',pagini:[
 B1('CARACTERISTICI')+L('element','Profile pentru iluminat și plinte gata finisate, din polistiren extrudat (HDPS), pentru interior (IL10 BLACK, IL11 BLACK și IL12 BLACK WALLSTYL®); difuzor din policarbonat inclus, LED neinclus.')+L('pensula','Miez negru și strat final negru')+L('apa','Rezistent la apă')+L('soc-negru','Rezistent la șocuri')+L('reciclare','100% reciclabil','fin')
 +B2('INFORMAȚII TEHNICE')+R('material','Material','Polistiren extrudat de înaltă densitate; spumă omogenă, cu celule fine și închise')+R('densitate','Densitate',doua('Plinte',`≈ 375${M3}`))
 +R('duritate','Duritatea suprafeței','<div style="display:grid;grid-template-columns:92pt 60pt 90pt;align-items:center"><span>Plinte</span><span>≈ 50</span><span style="text-align:center">'+SHORE+'</span></div>')+temp()+cov('fin'),
 absorb('0,36','Adecvat pentru încăperi umede')+toxic()+deseuri('Polistirenul poate fi reciclat în conformitate cu reglementările oficiale locale')+banda('UTILIZARE','margin-top:10pt')+suport()+unelte('WALLSTYL')+montaj()+depozit(false),
 banda('ADEZIVI')+`<table class="ad"><colgroup><col style="width:40%"><col><col></colgroup><thead><tr><td></td><th class="g" colspan="2" scope="colgroup">Lipire</th></tr><tr><td></td><th class="g">${t('ADEFIX® sau ADEFIX® BLACK')}</th><th class="g">${t('ADEFIX® PLUS')}</th></tr></thead><tbody><tr><th scope="row">PROFILE PENTRU ILUMINAT</th><td class="g"></td><td class="g pct">•</td></tr><tr><th scope="row">PLINTE</th><td class="g pct">•</td><td class="g"></td></tr></tbody></table>
 <div class="col">${P('Pentru montajul profilelor pentru iluminat și pentru montajul pe suprafețe neabsorbante, folosiți ADEFIX® PLUS.','ADEFIX® PLUS nu poate fi șlefuit sau vopsit.',RESPECTA,CURAT.replace('ADEFIX®: apă','ADEFIX® și ADEFIX® BLACK: apă'))}</div>`+observatii('margin-top:12pt')+juridice().replace('17pt','12pt')]}),
fisa({slug:'fisa-tehnica-nomastyl-noel-marquet-ro',titlu:'NOMASTYL®',antet:'nomastyl',alt:'NOMASTYL®',c:'#a6bac8',g:'#e4e9ee',data:'05-2023',pagini:[
 B1('CARACTERISTICI')+L('element','Cornișe din polistiren extrudat (PS), pentru interior')+L('pensula','<span>Grund acrilic alb mat, gata de vopsit (* cu excepția produselor de mai jos)<br><small style="font-size:7pt">* BW1, GL, GR, NE1 PURE, NE2 PURE, NE3 PURE, NE4 PURE, ST2, ST3, ST4, SL, T4</small></span>')+L('apa','Rezistent la apă')+L('reciclare','100% reciclabil','fin')
 +B2('INFORMAȚII TEHNICE')+R('material','Material','Polistiren extrudat; spumă omogenă, de culoare albă, cu celule fine și închise')+R('densitate','Densitate',`<span>≈ 60${M3}</span>`)+R('duritate','Duritatea suprafeței',doua('≈ 35 Shore A','DIN 53505/ISO 868',150))+temp()+cov()+absorb('1,65','Adecvat pentru încăperi umede (evitați contactul direct cu apa)').replace('class="rand ','class="rand fin '),
 toxic()+deseuri('Spuma poate fi reciclată în conformitate cu reglementările oficiale locale')+banda('UTILIZARE','margin-top:10pt')+suport()+unelte('NOMASTYL')+montaj()+finisaje()+depozit(),
 banda('ADEZIVI')+`<table class="ad"><colgroup><col style="width:33%"><col><col><col></colgroup><thead><tr><td></td><th class="g" scope="col">Lipire</th><th scope="col">Îmbinări cap la cap<br>și la colț</th><th class="g" scope="col">Chituire</th></tr><tr><td></td>${['g','','g'].map(k=>`<th class="${k}">${t('ADEFIX® / ADEFIX® PLUS')}</th>`).join('')}</tr></thead><tbody><tr><th scope="row">CORNIȘE</th><td class="g pct">•</td><td class="pct">•</td><td class="g pct">•</td></tr></tbody></table>
 <div class="col">${P(ROST,RESPECTA,'<b>Produse de curățare</b><br>Înainte de uscare: ADEFIX®: apă<br>După uscare: mecanic')}</div>`+observatii('margin-top:17pt')+juridice()]}),
...[['adefix-plus','ADEFIX® PLUS'],['adefix','ADEFIX®']].map(([k,n])=>{const p=k==='adefix-plus',lim=p?'EN/DE/FR/NL':'EN/IT/ES/PT';
 return fisa({slug:`fisa-tehnica-${k}-noel-marquet-ro`,titlu:n,antet:k,alt:n,c:'#565655',data:'05-2023',limbi:lim,m2:'',pagini:[
 B1('CARACTERISTICI')+(p?L('material','Adeziv alb, neutru și elastic, pe bază de polimeri hibrizi')+L('elastic','Elasticitate permanentă după polimerizare')+L('interior','Pentru interior')+L('timp','Întărire foarte rapidă','fin')
  :L('material','Adeziv-chit acrilic alb')+L('elastic','Își păstrează o ușoară elasticitate după uscare')+L('interior','Pentru interior')+L('pensula','Poate fi șlefuit și vopsit','fin'))
 +B2('INFORMAȚII TEHNICE')+R('material','Material',p?'Polimeri hibrizi':'Dispersii sintetice')+R('densitate','Consistență','Pastă')+R('culoare','Culoare','Alb')+R('duritate','Densitate',doua(p?'1,52 g/ml':'1,6 g/ml','DIN 53479'))
 +rand('','','Polimerizare',p?'Cu umiditatea din aer':'Polimerizare fizică','fin'),
 `<div style="display:grid;grid-template-columns:330pt 1fr;border-bottom:.7pt solid #000"><div>${R('corectie','Timp de corectare',p?'≈ 4 min':'≈ 5 – 10 min')}${R('uscare','Timp de uscare',p?'≈ 40 min':'≈ 6 – 8 h','fin')}</div><p style="border-left:.7pt solid #000;padding:6pt 8pt 6pt 12pt;display:flex;align-items:center">Valorile pot fi influențate de condițiile de mediu, precum temperatura, umiditatea, natura suportului etc.</p></div>`
 +(p?rand('','','Deformare maximă',`±${V}20${V}%`):'')+temp(p?'Între −20 °C și +70 °C':'Între +5 °C și +70 °C')
 +R('cov','COV<br><span style="font-weight:400">(compuși organici volatili)</span>',`<div style="display:grid;grid-template-columns:26pt 108pt 1fr 84pt;column-gap:8pt;align-items:center;font-size:8.4pt;line-height:11pt"><span>A+</span><span>Conform reglementărilor franceze</span><span>${p?`&lt; 3,81${V}% – 3,87${V}%<br>&lt; 57,28${V}g/l – 58,24${V}g/l`:`&lt; 0,012${V}%<br>&lt; 0,19152${V}g/l`}<br>Directiva 2010/75/UE</span><span>Consultați fișa cu date de securitate</span></div>`)
 +R('ambalaj','Ambalaj',doua(p?'290 ml':'310 ml','Cartuș'))+R('toxic','Reglementări privind substanțele periculoase','Respectați procedurile uzuale de securitate și sănătate în muncă. Consultați fișa cu date de securitate.')
 +deseuri('Eliminați conținutul/recipientul în conformitate cu reglementările locale/regionale/naționale/internaționale.')
 +banda('UTILIZARE','margin-top:10pt')+rand('','','Aplicare',p?P('Pentru realizarea rosturilor (3 mm) la produsele WALLSTYL® și ARSTYL® mai mari, cu înălțimea/ieșirea în relief de la 8 cm, pentru lipirea profilelor WALLSTYL® și ARSTYL® pe suprafețe neabsorbante, pentru profile flexibile, plinte în încăperi umede, montaj pe o singură latură (iluminare indirectă), plinte de acoperire și panouri/plăci de perete.')
  :P('Material de lipire, chituire și rostuire (3 mm) pentru produse din polistiren și poliuretan.','Pentru rosturile produselor WALLSTYL® și ARSTYL® mai mari, cu înălțimea/ieșirea în relief de la 8 cm, folosiți ADEFIX® PLUS.','Se curăță cu o lavetă umedă (apă).'))+suport(p?'':', absorbante').replace('class="rand ','class="rand fin '),
 R('fierastrau','Unelte','Pistol manual sau pneumatic')+R('curatare','Produse de curățare',p?'Înainte de uscare: terebentină. După uscare: mecanic.':'Înainte de uscare: apă. După uscare: mecanic.')+R('montaj','Temperatura de montaj',p?'Între +10 °C și +30 °C':'Între +15 °C și +25 °C')
 +(p?R('pensula','Finisare',P('ADEFIX® PLUS nu poate fi șlefuit sau vopsit și trebuie finisat cu ADEFIX®. Se tratează cu o lavetă îmbibată cu înlocuitor de terebentină.')):finisaje())+depozitAd()
 +banda('OBSERVAȚII IMPORTANTE','margin-top:8pt')+`<div class="col">${P(FIZIC,RESPECTA)}</div>`+juridice().replace('17pt','8pt')]})})];
scrie(Object.fromEntries(DOC));
