// Manualele de montaj, cap. 5 (profile pentru iluminat) și cap. 7 (elemente decorative). Rulare: node build-manuale.cjs
// Fundalul fiecărei pagini este originalul fără text; blocurile de mai jos folosesc coordonatele originale, în pt.
const {A,t,BAZA,SITE,TEL,WEB,df,CSSM,scrie}=require('./comun.cjs');
const at=(x,y,s,w)=>`style="left:${x}pt;top:${y}pt;${w?`width:${w}pt;`:''}${s||''}"`;
const T=(y,s)=>`<h2 class="abs titlu" style="top:${y}pt">${t(s)}</h2>`;                                    // titlu de pagină
const H=(y,s,x=290.6)=>`<h3 class="abs" ${at(x,y-1,'font:700 10pt/12pt Heros')}>${s}</h3>`;                  // subtitlu
const B=(y,a,x=290.6,w=249.5,c='')=>`<ul class="abs pasi ${c}" ${at(x,y-2,'',w)}>${a.map(s=>`<li>${t(s)}</li>`).join('')}</ul>`;
const N=(y,s,x,w)=>`<p class="abs" ${at(x,y-2,'font:700 8pt/12pt Heros',w)}>${t(s)}</p>`;                    // text îngroșat, casete
const COLT=y=>`<p class="abs colt" ${at(56.7,y,'',98.6)}>Colț interior</p><p class="abs colt" ${at(162.4,y,'',94.4)}>Colț exterior</p>`;
const DES=(a,b,c)=>[[a,''],[b,' STÂNGA'],[c,' DREAPTA']].map(([y,s])=>N(y-1.2,'COLȚ INTERIOR'+s,56.7,225)+N(y-1.2,'COLȚ EXTERIOR'+s,290.6,225)).join('');
const intreb=(y,a)=>`<div class="abs faq" ${at(76.5,y-1,'',448)}>${a.map(([q,...p])=>`<h3>${q}</h3>${p.map(x=>x.startsWith('<')?x:`<p>${t(x)}</p>`).join('')}`).join('')}</div>`;

function manual({slug,titlu,cap,nume,fundal,bg,stanga,subsolText,pagini}){const n=pagini.length+1;
 return `<!doctype html><html lang="ro"><head><meta charset="utf-8"><title>${titlu} · Manual de montaj · NOËL &amp; MARQUET</title><style>${BAZA}
 ${CSSM}.titlu{left:0;right:0;text-align:center;font:24.5pt/27pt Titlu}.colt{font:700 11pt/14pt Heros;text-align:center}.b.pasi{font:700 8pt/12pt Heros}
 .faq h3{font:700 10pt/12pt Heros;margin-bottom:4.5pt}.faq h3:not(:first-child){margin-top:21.5pt}.faq .pasi li{padding-left:7pt}</style></head><body>
<section class="pag" style="background:${bg}"><img class="fundal" src="${A(fundal+'-1.svg')}" alt="NOËL &amp; MARQUET Design Elements. Capitolul ${cap}, ediția 01·2026">
 <h1 class="abs" style="left:0;right:0;top:693pt;text-align:center;font:33pt/44pt Titlu">${nume}</h1>
 <p class="abs" style="left:0;right:0;top:759pt;text-align:center;font:11pt/14pt Light">Manual de montaj</p>
 <div class="abs" style="left:56.7pt;top:802pt">${df(16)}</div>
 <p class="abs" style="right:56.7pt;top:803.6pt;text-align:right;font:7.4pt/10.4pt Light">Distribuitor în România<br>${WEB} · ${TEL}</p></section>
${pagini.map((p,i)=>{const nr=i+2,st=stanga(nr);return `<section class="pag"><img class="fundal" src="${A(`${fundal}-${nr}.svg`)}" alt="Ilustrații pentru montaj, pagina ${cap}/${nr}">
${p}
<p class="abs" style="${st?'left:84pt':'right:84pt;text-align:right'};top:810.4pt;font:6.6pt/9pt Light">Distribuitor în România: Deco&amp;Flair Hub · ${WEB}<br>Traducere din limba engleză a ediției 01·2026</p>
${subsolText?`<p class="abs" style="${st?'right:56.7pt':'left:56.7pt'};top:814.3pt;font:8pt/12pt Light">Manual de montaj | ${subsolText}</p>`:''}</section>`}).join('\n')}</body></html>`}

const CONSUM='(vezi CONSUMUL DE ADEZIV)',FINISAJ='(vezi FINISAJ)';
const VARIO='Cutia de tăiat la unghi VARIO poate fi fixată pe blatul de lucru sau pe schelă cu suporturile de aluminiu existente și două menghine (neincluse).';
const ECHER=['Așezați echerul reglabil pe fundul cutiei de tăiat la unghi, cu o latură sprijinită de partea verticală a cutiei.','Măsurați distanța dintre cele două capete ale echerului.','Împărțiți valoarea la 2 și reglați ghidajul fierăstrăului la valoarea obținută.','Verificați ca fierăstrăul să treacă prin mijlocul șuruburilor de reglaj și corectați poziția dacă este necesar.'];
const COLTURI='Procedura este valabilă pentru colțuri interioare și exterioare (tăiere la unghi).';
const MASOARA='Măsurați unghiul colțului peretelui cu echerul reglabil.';
const slefuire=x=>`Șlefuiți ușor marginile tăiate și muchiile ${x} cu hârtie abrazivă fină (granulație 150 sau mai puțin) sau cu cutterul și îndepărtați praful cu un burete umed.`;
const rost=x=>`Aplicați adeziv ADEFIX® PLUS pe tăieturi și pe îmbinările de colț, astfel încât să se formeze un rost de 3 mm. Adezivul nu trebuie să formeze un cordon când ${x} sunt presate unele de altele. Dacă este necesar, adezivul ADEFIX® PLUS poate fi îndepărtat complet cu white spirit.`;
const EXCES='Îndepărtați excesul de adeziv, la nevoie cu un burete umed sau cu un șpaclu.',NETEZ='Neteziți rostul cu șpaclul de zugrav NOËL & MARQUET.'.replace('&','&amp;');

const cap5=[
 T(33,'Iluminare indirectă - Cornișe')
 +N(114.5,'Verificați dacă profilele sunt potrivite pentru montarea iluminatului indirect. Alegeți profilele astfel încât corpul de iluminat să fie ascuns, iar corpurile care degajă căldură să nu fie în contact direct cu profilele (distanță min. 3 cm). Dacă folosiți benzi LED, recomandăm montarea lor în șine de aluminiu pentru LED.',81.5,452)
 +H(197.8,'SUPRAFAȚA DE MONTAJ')+B(223.2,['Curată, uscată, fără praf, degresată și plană.','Dacă există deja tapet, verificați aderența acestuia.','Aplicați un grund pe suporturile foarte absorbante.','Aplicați un grund pe lemn.','Aplicați un grund pe metal.','Curățați plăcile ceramice.','Șlefuiți suprafețele lăcuite.'])
 +H(329.7,'PREGĂTIRE')+B(355,[VARIO,'Reglați glisierele cutiei de tăiat la unghi la înălțimea profilului sau la latura acestuia (distanța dintre marginea inferioară a profilului și tavan).'])
 +B(487.6,['Stabiliți înălțimea profilului pe perete, scăzând distanța dintre marginea superioară a profilului și tavan (min. 8 cm). Marcați înălțimea profilului pe perete cu un fir de trasat sau cu o nivelă laser.'])
 +B(631.6,[MASOARA])+COLT(746),
 B(91.6,ECHER)+N(187,COLTURI,290.6,249)+H(233.7,'TĂIERE')+B(259,['Tăiați profilul la unghi cu fierăstrăul potrivit:<br>NOMASTYL®: fierăstrău PS<br>ARSTYL®: fierăstrău HDPS/PU<br>WALLSTYL®: fierăstrău HDPS/PU'])+DES(368.5,512.6,656.3),
 B(91.6,[slefuire('profilului')])+H(378.1,'MONTAJ')+B(403.3,['Cu un pistol pentru cartușe, aplicați din abundență adeziv ADEFIX® PLUS, în cordon continuu, pe suprafețele de lipire '+CONSUM+'.'])
 +B(524.1,['Montați imediat cornișele, apăsând ușor (evitați presiunea cu degetele).','Montați cornișele astfel încât îmbinările la unghi și rosturile să fie plane, fără decalaj (treaptă).'])+B(667.4,[rost('profilele')]),
 B(91.6,['Finisați rostul de adeziv cu adeziv ADEFIX®.'])+B(235.7,[EXCES])+B(379.9,[NETEZ])
 +B(523.6,['Lăsați la uscat (min. 6 h), apoi șlefuiți ușor rosturile cu hârtie abrazivă (granulație 150 sau mai fină). Aveți grijă să nu îndepărtați prin șlefuire grundul sau folia!'])+B(667.5,['Finisați rosturile dinspre perete și îmbinările la unghi cu adeziv ADEFIX®.']),
 B(91.7,['Lăsați la uscat (min. 6 h). Aplicați vopseaua de finisaj în cel mult 4 săptămâni '+FINISAJ+' și montați LED-urile.','Ca alternativă, profilele de aluminiu pentru banda LED pot fi lipite pe suprafața de sprijin din spate după tăiere și înainte de lipirea profilelor.'])
 +T(414,'Cornișe NOMASTYL® sau WALLSTYL®<br>pentru iluminare indirectă')
 +B(499.4,['Dacă folosiți un profil de tip NOMASTYL® PLUS sau WALLSTYL® (cu excepția IL3, IL4, IL10, IL11 sau IL12), lipiți obligatoriu pe spate banda reflectorizantă NMC (rolă: lungime 50 m x lățime 5 cm). Astfel, lumina nu trece prin profil.','Corpurile de iluminat nu se așază în profil. Ele trebuie să aibă propriul sistem de fixare, cu excepția șirurilor LED continue sau a șinelor LED de aluminiu cu degajare redusă de căldură, &lt;70 °C.'])
 +N(686.8,'Pentru a reduce la minimum riscul de fisurare a rosturilor, puteți acoperi întregul profil cu un material nețesut fin. Folosiți un adeziv adecvat, de exemplu Ovalit V.',302,228),
 T(33.4,'WT4 WALLSTYL® - Completare')+B(91.6,['Înainte de montajul WT4, marcați pe perete poziția clemelor de montaj; prevedeți cel puțin 2 cleme pe baghetă (incluse în livrare).'])+B(235.6,['Fixați clemele pe perete.'])
 +B(379.4,['Aplicați un cordon de adeziv ADEFIX® PLUS pe spatele cornișei '+CONSUM+'.','Glisați profilul WT4 pe clemele de montaj; dacă este necesar, folosiți cuie, șuruburi sau puncte suplimentare de adeziv cald.<br>Pentru etapele următoare, vezi ILUMINARE INDIRECTĂ - CORNIȘE.']),
 T(33.1,'Iluminare indirectă - Plinte')+H(89.7,'PREGĂTIRE')+B(115,[VARIO])+B(235.6,['Reglați glisierele cutiei de tăiat la unghi la înălțimea plintei sau la latura acesteia ori scoateți-le, deoarece nu sunt necesare la tăierea plintelor.'])
 +B(379.6,[MASOARA])+COLT(493.4)+B(535.5,ECHER)+N(643,COLTURI,290.6,249),
 H(89.7,'TĂIERE')+B(115,['Așezați plinta pe pardoseală și marcați direcția de tăiere.'])+B(235.6,['Tăiați plinta la dimensiune în cutia de tăiat la unghi, cu fierăstrăul WALLSTYL®.','ATENȚIE: scoateți întotdeauna difuzorul din canalul LED înainte de a tăia profilul la dimensiune și tăiați-l separat, cu o unealtă potrivită.'])+DES(368.8,512.8,656.6),
 B(91.5,['Dacă folosiți un fierăstrău electric pentru tăieri la unghi, discul trebuie să fie adecvat pentru materiale sintetice. Tăiați la turație ridicată.'])
 +N(160.7,'Scoateți difuzorul LED înainte de tăiere (risc de așchiere) și tăiați-l la dimensiune cu un fierăstrău manual.',313.2,218)+B(235.7,['La îmbinările de continuare, tăiați profilele la 45°.'])
 +B(379.6,[slefuire('plintei')])+H(665.9,'MONTAJ')+B(691.1,['Cu un pistol pentru cartușe, aplicați din abundență adeziv ADEFIX® PLUS, în cordon continuu, pe spatele plintei '+CONSUM+'.','Folosiți ADEFIX® PLUS ca adeziv pentru montajul pe suporturi neabsorbante sau în încăperi umede.']),
 B(91.7,['Montați imediat profilele, apăsând ușor.','Montați profilele astfel încât îmbinările la unghi și rosturile să fie plane, fără decalaj (treaptă).'])+B(235.6,[EXCES,NETEZ])+B(523.4,[rost('plintele')])+B(667.7,['Lăsați adezivul la uscat (min. 6 ore), apoi finisați rosturile și îmbinările la unghi cu adeziv ADEFIX®.']),
 B(236.3,['Lăsați la uscat (min. 6 h). Aplicați vopseaua de finisaj în cel mult 4 săptămâni '+FINISAJ+'. Difuzorul trebuie scos înainte de vopsire.'])+B(380.3,['După uscare, montați benzile LED și difuzorul.'])
 +N(456.2,'Conectarea la rețeaua electrică trebuie realizată de un electrician calificat.',312,218),
 T(33.4,'Profile pentru iluminat - Întrebări frecvente').replace('24.5pt','').replace('class="abs titlu" style="','class="abs titlu" style="left:20pt;right:70pt;font-size:23pt;')
 +intreb(97.5,[['1.&nbsp; Ce tip de LED este recomandat?','Alegerea benzilor LED depinde de culoarea dorită a luminii, de fluxul luminos dorit și de locul de utilizare. Având în vedere evoluțiile numeroase și rapide din domeniu, nu putem recomanda o anumită bandă LED.'],
  ['2.&nbsp; Unde se montează cablul și driverul?','Cablul: există suficient spațiu în spatele profilului.','Driverul: amplasarea depinde de dimensiunea și forma driverului și de profilul pentru iluminat folosit. Locul ideal trebuie stabilit din timp, în funcție de condițiile de montaj.'],
  ['3.&nbsp; Din ce material este difuzorul și ce finisaj are?','ABS – OPAL'],
  ['4.&nbsp; Cum se evită punctele luminoase?','Cu cât sunt mai multe LED-uri pe metru, cu atât punctele luminoase sunt mai puțin vizibile. Difuzorul asigură, în plus, o lumină uniformă, indirectă și fără efect de orbire.'],
  ['5.&nbsp; Care este temperatura maximă?','Profilul rezistă la +70 °C, prin urmare temperatura LED-urilor nu trebuie să depășească 70 °C.'],
  ['6.&nbsp; Este necesară o șină de aluminiu sau un sistem de disipare a căldurii?','Datorită temperaturilor scăzute de suprafață ale tehnologiei LED, practic nu există radiație infraroșie. De aceea, căldura trebuie evacuată prin disipatoare, pentru o funcționare optimă. În acest scop se recomandă profile sau șine de aluminiu. Acumularea de căldură apărută când nu se folosesc disipatoarele recomandate poate afecta durata de viață a LED-urilor și aderența benzilor adezive.','Respectați întotdeauna recomandările producătorului.'],
  ['7.&nbsp; Cine poate realiza conexiunea electrică?','Conexiunea trebuie realizată de un electrician calificat.'],
  ['8.&nbsp; Ce drivere sunt potrivite?','Pentru benzile LED sunt potrivite sursele de curent continuu (cu tensiunea exactă, în volți). Puterea driverului trebuie să fie întotdeauna mai mare decât puterea totală a benzii care se montează!','Exemplu:','<ul class="pasi"><li>LED: 9,6 W/metru</li><li>Lungime totală: 5 metri</li><li>Putere: 9,6 x 5 = 48 W, rotunjit = 50 W.</li></ul>','<p style="padding-left:14.2pt;text-indent:-14.2pt"><span style="display:inline-block;width:14.2pt;text-indent:0;font-family:DejaVu Sans,sans-serif">➔</span>Puterea driverului: alegeți driverul cu puterea imediat superioară, de ex. 70 W. Respectați întotdeauna specificațiile tehnice ale benzii LED.</p>']]),
 intreb(61.5,[['9.&nbsp; Cum se procedează la colțuri?','Pentru montajul orizontal, folosiți sisteme de benzi LED cu conectare ușoară în unghi. Astfel, lumina este uniformă și în zona colțului, iar banda nu se deteriorează mecanic. Pentru montajul vertical sunt disponibile și colțuri gata de utilizare.'],
  ['10. Se pot vopsi profilele?','Fețele vizibile ale profilelor sunt grunduite și pot fi vopsite '+FINISAJ+'. La IL10/11/12, difuzorul trebuie scos înainte de vopsire, iar în zona în care se prinde de profil nu trebuie să rămână margini sau picături de vopsea. Acestea pot afecta fixarea difuzorului.'],
  ['11. Se pot monta profilele în încăperi umede?','Profilele sunt rezistente la apă. În funcție de locul de montaj, este necesar să alegeți LED-uri și drivere rezistente la apă.'],
  ['12. Ce adeziv este recomandat?','Consultați calculatorul consumului de adeziv de pe site-ul nostru: <a href="https://noel-marquet.com">noel-marquet.com</a>'],
  ['Vă recomandăm să contactați un electrician sau producătorul LED-urilor pentru un montaj sigur și corect al LED-urilor!']]),
];
const cap7=[
 T(33,'Rozete ARSTYL®')+H(89.7,'PREGĂTIRE')+B(115,['Aliniați rozeta pe tavan, măsurați și marcați poziția acesteia.','Dacă este necesar, faceți o deschidere pentru cablul electric și corpul de iluminat (carotă, cutter).'])
 +H(233.8,'MONTAJ')+B(259,['Aplicați un cordon de adeziv ADEFIX® pe toată marginea rozetei '+CONSUM+'.','Dacă este necesar, folosiți suplimentar adeziv cald.'])+B(379.6,['Așezați rozeta pe tavan și fixați-o, la nevoie, cu cuie de oțel.','Etanșați rostul de pe contur cu ADEFIX®.'])
 +B(549,['Rozetele ARSTYL® sunt grunduite din fabrică.','Rozetele nu sunt destinate să susțină sarcini. Corpurile de iluminat trebuie fixate într-un suport solid (tavan).','Toate produsele grunduite și zonele chituite trebuie acoperite cu un strat final de vopsea în cel mult 4 săptămâni de la montaj '+FINISAJ+'.','Dacă folosiți suplimentar adeziv cald, în general nu este necesară răcirea lui prealabilă.','Dacă rozetele sunt folosite în apropierea corpurilor de iluminat, temperatura nu trebuie să depășească +70 °C.','Rozetele ARSTYL® pot fi folosite și la exterior. În acest caz, spatele lor trebuie tratat înainte de utilizare cu un grund sintetic. Lipirea și rostuirea se fac cu adezivul de montaj DOMOSTYL® '+FINISAJ+'.'],73.7,455,'b'),
 T(33.2,'Pilaștri ARSTYL®')+H(90,'PREGĂTIRE')+B(115.8,['Stabiliți poziția pilastrului. La montajul într-un gol de trecere, țineți cont că baza și capitelul sunt mai mari decât fusul canelat.','Reglați și marcați poziția cu nivela cu bulă sau cu firul cu plumb.'])+B(235.6,['Ajustați lungimea pilastrului.'])
 +H(521.7,'TĂIERE')+B(547,['Tăiați baza la lungimea potrivită (fierăstrău HDPS/PU).','Dacă există plinte, faceți decupajul suficient de mare.'])
 +B(667.6,['Dacă înălțimea disponibilă este sub 235 cm, scurtați partea centrală canelată, tăind-o la mijloc (două tăieturi). Astfel nu mai este nevoie să retezați capetele canelurilor.','Pilastrul poate fi și prelungit în același mod.']),
 B(91.7,['Șlefuiți ușor marginile tăiate cu hârtie abrazivă și îndepărtați praful.'])+H(233.7,'MONTAJ')+B(258.9,['Aplicați un cordon de adeziv ADEFIX® pe suprafețele de lipire de pe spatele bazei.','Poziționați baza.','Procedați la fel cu fusul canelat și cu capitelul.'])
 +B(379.5,['Lipiți rosturile verticale și îmbinările la unghi cu adezivul pentru rosturi ADEFIX® PLUS '+CONSUM+'.'])+B(523.5,['Neteziți cu adeziv ADEFIX®.','Prevedeți un rost de adeziv de cel puțin 3 mm între elementele pilastrului.'])
 +B(667.6,['Lăsați adezivul la uscat (min. 6 ore), apoi șlefuiți ușor exteriorul rosturilor (hârtie abrazivă cu granulație 150 sau mai puțin) și retușați-le din nou cu adeziv ADEFIX®.']),
 B(91.4,['Chituiți rosturile exterioare cu adeziv ADEFIX®.'])+B(235.6,['Pilaștrii ARSTYL® sunt grunduiți din fabrică.','Toate produsele grunduite, precum și zonele rostuite și chituite trebuie acoperite cu un strat final în cel mult două săptămâni de la montaj '+FINISAJ+'.'])
 +N(699,'Dacă montați un profil mare între perete și tavan, puteți renunța la capitel. În schimb, puteți duce profilul în jurul părții centrale a pilastrului canelat, de exemplu, aici, cu Z40 ARSTYL®.',304.7,226),
];
scrie({'manual-montaj-profile-pentru-iluminat-noel-marquet-ro':manual({titlu:'Profile pentru iluminat',cap:5,nume:'Profile pentru iluminat',fundal:'manual5',bg:'rgb(211,210,199)',stanga:n=>n%2===0,subsolText:'Profile pentru iluminat',pagini:cap5}),
 'manual-montaj-elemente-decorative-rozete-pilastri-arstyl-noel-marquet-ro':manual({titlu:'Elemente decorative: rozete și pilaștri ARSTYL®',cap:7,nume:'Elemente decorative',fundal:'manual7',bg:'rgb(214,222,224)',stanga:n=>n===2||n===4,subsolText:'',pagini:cap7})});
