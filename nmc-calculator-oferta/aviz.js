/* Foaia „Avize”: aviz de însoțire a mărfii creat din orice ofertă (NMC România, NMC Parteneri, Deco&Flair).
   „Transformă în aviz” preia clientul și produsele cu prețul final (după discounturile pe linie și generale), în lei, fără TVA.
   Avizul se poate edita, salva (arhivă), descărca PDF / Word sau printa. Serviciile și transportul nu intră pe aviz.
   Inserat de build.py; folosește S, B, BRANDS, calc, lineVal, TVA, store, toast, download, esc, norm, num, todayISO,
   zipStore, b64bytes, table, tr, cell, cp, para, fmtL, roD, framed, setMode. */
const AV_SUP = {
  nmc:{name:"NMC STIL DISTRIBUTION SRL", serie:"NMC", lines:[["Nr. Reg. Com.","J40/1507/2004"],["C.U.I.","RO16109528"],["Sediu social","Str. Mânzului nr. 6, Sector 1, București, cod poștal 014613"],["Punct de lucru","Autostrada București–Pitești km 13, Clădirea A, Sat Chiajna, Com. Chiajna, Jud. Ilfov"],["Cont","RO77 BRDE 410S V749 2980 4100 – B.R.D. Militari"],["Capital social","30.200 RON"],["Tel.","021.319.35.35 · www.nmcromania.ro"]]},
  df:{name:"Deco & Flair Hub SRL", serie:"DF", lines:[["Nr. Reg. Com.","J2026031505008"],["C.U.I.","RO 54681700"],["Sediu social","Str. Faurei nr. 1, Sector 1, București"],["Depozit","Str. Comerțului nr. 3, Domnești, Ilfov"],["Cont","RO95 INGB 0000 9999 1984 0357 – ING Bank"],["Tel.","0723 300 603 · office@decoflair.ro · decoflair.ro"]]}
};
const avSupKey = b => b==="df" ? "df" : "nmc";
const r4 = x => Math.round(x*10000)/10000;
let AV;
function avNextNr(serie){ const k="av_counter_"+serie; const n=(store.get(k)||0)+1; store.set(k,n); return String(n) }
function avBlank(brand){ const k=avSupKey(brand||"nmc"); return {id:"",brand:k,serie:AV_SUP[k].serie,nr:avNextNr(AV_SUP[k].serie),data:todayISO(),client:{},lines:[],showPrices:true,delegat:"",ci:"",eliberat:"",auto:"",expData:todayISO(),expOra:"",obs:"",sursa:""} }
function avSave(){ store.set("av_draft",AV); clearTimeout(avSave.t); avSave.t=setTimeout(avArhSave,400) }

/* ---------- ofertă → aviz ---------- */
function avFromOffer(){
  if(!S||!S.lines.length){ toast("Oferta nu are produse"); return }
  const t=calc(), afterLine=t.gross-t.lineDisc, genF=afterLine>0?t.prod/afterLine:1;
  const goods=S.lines.filter(l=>!l.svc&&(+l.q||0)>0);
  if(!goods.length){ toast("Oferta are doar servicii — nu e nimic de trecut pe aviz"); return }
  AV=avBlank(B.id==="np"?(S.firma==="df"?"df":"nmc"):B.id);
  AV.client={nume:S.client.c_nume||"",cui:S.client.c_cui||"",reg:S.client.c_reg||"",adr:S.client.c_adr||"",livr:S.client.c_livr||"",pers:S.client.c_pers||"",tel:S.client.c_tel||""};
  AV.lines=goods.map(l=>({c:l.c||"",n:l.n||"",u:l.u||"buc",q:+l.q,p:r4(lineVal(l)*genF/(1+TVA)/(+l.q))}));   // preț unitar final, fără TVA, în lei
  AV.sursa=`${B.name} · oferta ${S.nr} din ${roD(S.data)}`;
  AV.obs=S.lines.some(l=>l.svc)?"Serviciile din ofertă nu sunt trecute pe aviz.":"";
  setMode("av"); avRenderAll(); avSave(); toast(`Aviz ${AV.serie} ${AV.nr} creat din oferta ${S.nr}`);
}

/* ---------- afișare ---------- */
const AVF=[["avSerie","serie"],["avNr","nr"],["avData","data"],["avDelegat","delegat"],["avCi","ci"],["avEliberat","eliberat"],["avAuto","auto"],["avExpData","expData"],["avExpOra","expOra"],["avObs","obs"]];
const AVC=[["avCNume","nume"],["avCCui","cui"],["avCReg","reg"],["avCAdr","adr"],["avCLivr","livr"]];
function avRenderHead(){
  const sp=AV_SUP[AV.brand]; $("avBrand").value=AV.brand;
  $("avLogo").src=BRANDS[AV.brand==="df"?"df":"nmc"].logo; $("avLogo").className="logo "+(AV.brand==="df"?"df":"");
  $("avSup").innerHTML=`<b>Furnizor: ${esc(sp.name)}</b><br>`+sp.lines.map(([k,v])=>`${esc(k)}: ${esc(v)}`).join("<br>");
  AVF.forEach(([id,k])=>$(id).value=AV[k]??""); AVC.forEach(([id,k])=>$(id).value=AV.client[k]??"");
  $("avPrices").checked=AV.showPrices; $("avSursa").textContent=AV.sursa?`Creat din: ${AV.sursa}`:"";
}
const avTot = () => { const f=Math.round(AV.lines.reduce((a,l)=>a+(+l.q||0)*(+l.p||0),0)*100)/100; return {f,tva:Math.round(f*TVA*100)/100,c:Math.round(f*(1+TVA)*100)/100} };
function avRender(){
  const sp=AV.showPrices, inp=(i,k,v,w,al)=>`<input data-i="${i}" data-k="${k}" value="${esc(v??"")}" ${al?`inputmode="decimal"`:""} style="${w?`width:${w}px;`:"width:100%;"}${al?"text-align:right":""}">`;
  $("avRows").innerHTML = AV.lines.length ? AV.lines.map((l,i)=>`<tr><td class="um">${i+1}</td><td>${inp(i,"c",l.c,100)}</td><td>${inp(i,"n",l.n)}</td><td>${inp(i,"u",l.u,60)}</td>
      <td class="n">${inp(i,"q",String(l.q).replace(".",","),80,1)}</td>
      <td class="n">${sp?inp(i,"p",fmtL(l.p).replace(/\./g,""),100,1):'<span class="um">—</span>'}</td>
      <td class="n val" data-v="${i}">${sp?fmtL((+l.q||0)*(+l.p||0)):"—"}</td>
      <td class="noprint"><button class="x" data-del="${i}" aria-label="Șterge rândul ${i+1}">×</button></td></tr>`).join("")
    : `<tr class="emptyrow"><td colspan="8">Niciun produs. Folosește „Transformă în aviz” dintr-o ofertă sau adaugă rânduri.</td></tr>`;
  avRenderTot(); $("avState").textContent=`Aviz ${AV.serie} ${AV.nr}${AV.id?" · salvat automat":""}`;
}
function avRenderTot(){ const t=avTot(); $("avTot").innerHTML = AV.showPrices ? `<div><span>Total fără TVA</span><span>${fmtL(t.f)} lei</span></div><div><span>TVA 21%</span><span>${fmtL(t.tva)} lei</span></div><div class="grand"><span>Total cu TVA</span><span>${fmtL(t.c)} lei</span></div>` : `<div><span>Aviz fără prețuri</span><span>${AV.lines.length} poziții</span></div>` }
function avRenderAll(){ avRenderHead(); avRender() }

/* ---------- editare ---------- */
AVF.forEach(([id,k])=>$(id).addEventListener("input",e=>{ AV[k]=e.target.value; if(k==="serie"||k==="nr") $("avState").textContent=`Aviz ${AV.serie} ${AV.nr}`; avSave() }));
AVC.forEach(([id,k])=>$(id).addEventListener("input",e=>{ AV.client[k]=e.target.value; avSave() }));
$("avBrand").addEventListener("change",e=>{ AV.brand=e.target.value; AV.serie=AV_SUP[AV.brand].serie; avRenderHead(); avSave() });
$("avPrices").addEventListener("change",e=>{ AV.showPrices=e.target.checked; avRender(); avSave() });
$("avRows").addEventListener("input",e=>{ const i=e.target.dataset.i,k=e.target.dataset.k; if(i==null) return; const l=AV.lines[i];
  l[k] = k==="q"||k==="p" ? num(e.target.value) : e.target.value;
  if(k==="q"||k==="p"){ const v=document.querySelector(`[data-v="${i}"]`); if(v) v.textContent=fmtL((+l.q||0)*(+l.p||0)); avRenderTot() } avSave() });
$("avRows").addEventListener("click",e=>{ if(e.target.dataset.del!=null){ AV.lines.splice(+e.target.dataset.del,1); avRender(); avSave() } });
$("avAdd").onclick=()=>{ AV.lines.push({c:"",n:"",u:"buc",q:1,p:0}); avRender(); avSave(); [...$("avRows").querySelectorAll('input[data-k="n"]')].at(-1)?.focus() };
$("avNew").onclick=async()=>{ await avArhSave(); AV=avBlank(AV.brand); avRenderAll(); avSave(); toast(`Aviz nou: ${AV.serie} ${AV.nr}`) };
$("toAviz").onclick=()=>{ save(); avFromOffer() };

/* ---------- arhivă ---------- */
function avDb(){ return avDb.p || (avDb.p=new Promise((res,rej)=>{ const r=indexedDB.open("avize_arhiva",1); r.onupgradeneeded=()=>r.result.createObjectStore("a",{keyPath:"id"}); r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error) })) }
async function avAll(){ try{ const d=await avDb(); return await new Promise(r=>{ const q=d.transaction("a").objectStore("a").getAll(); q.onsuccess=()=>r(q.result||[]); q.onerror=()=>r([]) }) }catch(e){ return [] } }
async function avPut(o){ try{ const d=await avDb(); await new Promise(r=>{ const t=d.transaction("a","readwrite"); t.objectStore("a").put(o); t.oncomplete=r; t.onerror=r }) }catch(e){} }
async function avDel(id){ try{ const d=await avDb(); await new Promise(r=>{ const t=d.transaction("a","readwrite"); t.objectStore("a").delete(id); t.oncomplete=r; t.onerror=r }) }catch(e){} }
async function avArhSave(){
  if(!AV||(!AV.lines.length&&!(AV.client.nume||"").trim())) return;
  if(!AV.id){ AV.id=Date.now().toString(36)+Math.random().toString(36).slice(2,7); store.set("av_draft",AV) }
  await avPut({id:AV.id,serie:AV.serie,nr:AV.nr,data:AV.data,client:AV.client.nume||"",brand:AV.brand,poz:AV.lines.length,val:avTot().f,sursa:AV.sursa,updated:new Date().toISOString(),state:JSON.parse(JSON.stringify(AV))});
  $("avState").textContent=`Aviz ${AV.serie} ${AV.nr} · salvat automat ${new Date().toLocaleTimeString("ro-RO",{hour:"2-digit",minute:"2-digit"})}`;
  if(!$("avHist").hidden) avHistDraw();
}
async function avHistDraw(){
  const q=norm($("avHistQ").value.trim()), all=(await avAll()).sort((a,b)=>b.updated.localeCompare(a.updated));
  const L=all.filter(o=>!q||norm([o.serie,o.nr,o.client,o.sursa,roD(o.data)].join(" ")).includes(q));
  $("avHistCount").textContent=`${L.length} din ${all.length}`;
  $("avHistRows").innerHTML = L.length ? L.map(o=>`<tr data-id="${o.id}" class="${o.id===AV.id?"cur":""}"><td class="code">${esc(o.serie)} ${esc(o.nr)}</td><td class="um">${roD(o.data)}</td><td>${esc(o.client||"—")}<small>${esc(o.sursa||"")}</small></td>
      <td class="um">${o.brand==="df"?"Deco&amp;Flair":"NMC"}</td><td class="n um">${o.poz}</td><td class="n val">${fmtL(o.val)} lei</td>
      <td class="acts">${o.id===AV.id?'<span class="um">deschis acum</span>':'<button type="button" class="btn sm" data-a="open">Deschide</button>'} <button type="button" class="btn sm" data-a="dup">Duplică</button> <button type="button" class="btn sm danger" data-a="del">Șterge</button></td></tr>`).join("")
    : `<tr class="emptyrow"><td colspan="7">${all.length?"Niciun aviz nu se potrivește căutării.":"Încă nu există avize. Deschide o ofertă și apasă „Transformă în aviz”."}</td></tr>`;
}
$("avHistBtn").onclick=()=>{ const h=$("avHist"); h.hidden=!h.hidden; if(!h.hidden){ avHistDraw(); $("avHistQ").focus() } };
$("avHistClose").onclick=()=>{ $("avHist").hidden=true }; $("avHistQ").addEventListener("input",avHistDraw);
$("avHistRows").addEventListener("click",async e=>{ const b=e.target.closest("button[data-a]"); if(!b) return; const id=b.closest("tr").dataset.id, o=(await avAll()).find(x=>x.id===id); if(!o) return;
  if(b.dataset.a==="del"){ if(b.dataset.sure){ await avDel(id); avHistDraw(); toast("Aviz șters") } else { b.dataset.sure="1"; b.textContent="Sigur? Șterge" } return }
  await avArhSave(); AV=JSON.parse(JSON.stringify(o.state));
  if(b.dataset.a==="dup"){ AV.id=""; AV.nr=avNextNr(AV.serie); AV.data=todayISO(); AV.expData=todayISO() }
  avRenderAll(); avSave(); avHistDraw(); toast(b.dataset.a==="dup"?`Copie: ${AV.serie} ${AV.nr}`:`Deschis: ${AV.serie} ${AV.nr}`) });

/* ---------- export ---------- */
const avFile = ext => `Aviz-${(AV.serie+"-"+AV.nr).replace(/[^\w-]+/g,"-")}${AV.client.nume?"-"+AV.client.nume.normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^\w]+/g,"-").slice(0,40):""}.${ext}`;
function avWarn(){ if(!AV.lines.length){ toast("Avizul nu are produse"); return false } return true }
const avCliLines = () => [["Cumpărător",AV.client.nume],["Nr. Reg. Com.",AV.client.reg],["C.U.I.",AV.client.cui],["Sediul",AV.client.adr],["Adresa de livrare",AV.client.livr]].filter(x=>(x[1]||"").trim());
const avExpLines = () => [["Numele delegatului",AV.delegat],["B.I./C.I. seria și nr.",AV.ci],["Eliberat(ă) de",AV.eliberat],["Mijloc de transport nr.",AV.auto],["Expedierea s-a efectuat în prezența noastră la data",roD(AV.expData)+(AV.expOra?" ora "+AV.expOra:"")]];
function avPDF(){
  const {jsPDF}=window.jspdf, d=new jsPDF({unit:"mm",format:"a4"}), INK=[34,37,42], MU=[108,111,118], LN=[150,150,150], SO=[246,244,241];
  d.addFileToVFS("Roboto-Regular.ttf",FONT_R); d.addFont("Roboto-Regular.ttf","Roboto","normal"); d.addFileToVFS("Roboto-Bold.ttf",FONT_B); d.addFont("Roboto-Bold.ttf","Roboto","bold");
  const W=210,M=12,R=W-M, txt=(s,x,y,o={})=>{d.setFont("Roboto",o.b?"bold":"normal");d.setFontSize(o.s||8.5);d.setTextColor(...(o.c||INK));d.text(String(s),x,y,o.a?{align:o.a}:undefined)};
  const sp=AV_SUP[AV.brand], br=BRANDS[AV.brand==="df"?"df":"nmc"], [lw,lh]=br.logoMM;
  d.setDrawColor(...LN); d.setLineWidth(.3); d.rect(M,10,W-2*M,66);
  d.addImage(br.logo,"PNG",M+3,13,lw*.7,lh*.7);
  let y=18.5+lh*.7; txt("Furnizor: "+sp.name,M+3,y,{b:1,s:8.6}); y+=4;
  sp.lines.forEach(([k,v])=>{ const L=d.splitTextToSize(`${k}: ${v}`,70); L.forEach(t=>{ txt(t,M+3,y,{s:7.4}); y+=3.4 }) });
  // trei coloane: furnizor (stânga, până la 84 mm) · titlu + serie (centru) · cumpărător (dreapta, de la 136 mm)
  txt("AVIZ DE ÎNSOȚIRE",110,22,{b:1,s:12,a:"center"}); txt("A MĂRFII",110,27.5,{b:1,s:12,a:"center"});
  d.rect(88,33,44,15); txt(`Seria: ${AV.serie}   Nr.: ${AV.nr}`,110,39,{b:1,s:8.8,a:"center"}); txt(`Data: ${roD(AV.data)}`,110,44.5,{s:8.4,a:"center"});
  let cy=16; avCliLines().forEach(([k,v])=>{ const L=d.splitTextToSize(`${k}: ${v}`,58); L.forEach((t,i)=>{ txt(t,137,cy,{s:k==="Cumpărător"&&!i?8.6:7.6,b:k==="Cumpărător"}); cy+=3.8 }) });
  const sv=AV.showPrices, T=avTot();
  d.autoTable({startY:80,margin:{left:M,right:M,bottom:16},theme:"grid",
    head:[["Nr. crt.","Denumirea produselor sau a serviciilor","U.M.","Cantitatea",...(sv?["Prețul unitar (fără TVA) -lei-","Valoarea -lei-"]:[])]],
    body:AV.lines.map((l,i)=>[String(i+1),(l.c?l.c+" – ":"")+l.n,l.u,String(+l.q).replace(".",","),...(sv?[fmtL(l.p),fmtL((+l.q||0)*(+l.p||0))]:[])]),
    foot:sv?[["","Total","","","",fmtL(T.f)]]:undefined,
    styles:{font:"Roboto",fontSize:8.2,textColor:INK,cellPadding:1.6,lineColor:LN,lineWidth:.2,valign:"middle"},
    headStyles:{fillColor:SO,textColor:INK,fontStyle:"bold",fontSize:7.4,halign:"center"},footStyles:{fillColor:SO,textColor:INK,fontStyle:"bold",halign:"right"},
    columnStyles:Object.assign({0:{cellWidth:13,halign:"center"},2:{cellWidth:14,halign:"center"},3:{cellWidth:22,halign:"right"}},sv?{4:{cellWidth:30,halign:"right"},5:{cellWidth:30,halign:"right"}}:{})});
  y=d.lastAutoTable.finalY+5;
  if(sv){ txt(`Total fără TVA: ${fmtL(T.f)} lei   ·   TVA 21%: ${fmtL(T.tva)} lei   ·   Total cu TVA: ${fmtL(T.c)} lei`,R,y,{s:8.6,b:1,a:"right"}); y+=6 }
  if(AV.obs.trim()){ d.setFont("Roboto","normal");d.setFontSize(8.2);const L=d.splitTextToSize("Observații: "+AV.obs.trim(),W-2*M); d.setTextColor(...INK); d.text(L,M,y); y+=L.length*3.8+3 }
  if(y>245){ d.addPage(); y=16 }
  d.rect(M,y,W-2*M,38); d.line(M+62,y,M+62,y+38); d.line(R-50,y,R-50,y+38);
  txt("Semnătura și ștampila",M+3,y+5,{s:7.6,c:MU}); txt("furnizorului",M+3,y+9,{s:7.6,c:MU});
  txt("Date privind expediția",M+65,y+5,{b:1,s:8}); avExpLines().forEach(([k,v],i)=>txt(`${k}: ${v||"……………"}`,M+65,y+10+i*5,{s:7.4}));
  txt("Semnătura de primire",R-47,y+5,{s:7.6,c:MU});
  if(AV.sursa) txt(AV.sursa,M,290,{s:6.8,c:MU});
  return d.output("blob");
}
function avDOCX(){
  const sp=AV_SUP[AV.brand], br=BRANDS[AV.brand==="df"?"df":"nmc"], sv=AV.showPrices, T=avTot(), FULL=10466;
  const cx=Math.round(br.logoMM[0]*.7*36000), cy=Math.round(br.logoMM[1]*.7*36000);
  const logo=`<w:p><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${cx}" cy="${cy}"/><wp:docPr id="1" name="Logo"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="1" name="logo.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${cx}" cy="${cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>`;
  let body=table([3700,3066,3700],[tr(
    cell(logo+cp("Furnizor: "+sp.name,{b:1,s:9})+sp.lines.map(([k,v])=>cp(`${k}: ${v}`,{s:7.5})).join(""),3700)+
    cell(cp("AVIZ DE ÎNSOȚIRE A MĂRFII",{b:1,s:13,a:"center"})+cp(" ",{s:6})+cp(`Seria: ${AV.serie}   Nr. aviz: ${AV.nr}`,{b:1,s:9.5,a:"center"})+cp(`Data: ${roD(AV.data)}`,{s:9,a:"center"}),3066)+
    cell(avCliLines().map(([k,v])=>cp(`${k}: ${v}`,{s:k==="Cumpărător"?9:8,b:k==="Cumpărător"})).join(""),3700))]);
  body+=para("",{after:120});
  const Wc=sv?[700,4466,800,1300,1600,1600]:[800,6766,1100,1800], H=["Nr. crt.","Denumirea produselor sau a serviciilor","U.M.","Cantitatea",...(sv?["Prețul unitar (fără TVA) -lei-","Valoarea -lei-"]:[])];
  const rows=[tr(H.map((h,i)=>cell(cp(h,{s:7.5,b:1,a:"center"}),Wc[i],{fill:"F6F4F1"})).join(""),1),
    ...AV.lines.map((l,i)=>tr([String(i+1),(l.c?l.c+" – ":"")+l.n,l.u,String(+l.q).replace(".",","),...(sv?[fmtL(l.p),fmtL((+l.q||0)*(+l.p||0))]:[])].map((v,j)=>cell(cp(v,{s:8.5,a:j===0||j===2?"center":j>=3?"right":undefined}),Wc[j])).join("")))];
  if(sv) rows.push(tr(["","Total","","","",fmtL(T.f)].map((v,j)=>cell(cp(v,{s:8.5,b:1,a:j>=3?"right":undefined}),Wc[j],{fill:"F6F4F1"})).join("")));
  body+=table(Wc,rows);
  if(sv) body+=para(`Total fără TVA: ${fmtL(T.f)} lei · TVA 21%: ${fmtL(T.tva)} lei · Total cu TVA: ${fmtL(T.c)} lei`,{b:1,s:9.5,a:"right",before:100});
  if(AV.obs.trim()) body+=para("Observații: "+AV.obs.trim(),{s:9,before:100});
  body+=para("",{after:120})+table([3000,4966,2500],[tr(cell(cp("Semnătura și ștampila furnizorului",{s:8,c:"6C6F76"})+para("",{after:900}),3000)+
    cell(cp("Date privind expediția",{b:1,s:9})+avExpLines().map(([k,v])=>cp(`${k}: ${v||"……………"}`,{s:8})).join(""),4966)+
    cell(cp("Semnătura de primire",{s:8,c:"6C6F76"}),2500))]);
  if(AV.sursa) body+=para(AV.sursa,{s:7,c:"6C6F76",before:200});
  const doc=`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"><w:body>${body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="600" w:right="720" w:bottom="600" w:left="720" w:header="360" w:footer="360" w:gutter="0"/></w:sectPr></w:body></w:document>`;
  const enc=new TextEncoder(), files=[
    ["[Content_Types].xml",`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>`],
    ["_rels/.rels",`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>`],
    ["word/_rels/document.xml.rels",`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/logo.png"/></Relationships>`],
    ["word/document.xml",doc]].map(([n,c])=>({name:n,data:enc.encode(c)}));
  files.push({name:"word/media/logo.png",data:b64bytes(br.logo.split(",")[1])});
  return zipStore(files,"application/vnd.openxmlformats-officedocument.wordprocessingml.document");
}
$("avPdf").onclick=()=>{ if(!avWarn()) return; download(avPDF(),avFile("pdf")); toast("PDF descărcat: "+avFile("pdf")) };
$("avDoc").onclick=()=>{ if(!avWarn()) return; download(avDOCX(),avFile("docx")); toast("Word descărcat: "+avFile("docx")) };
$("avPrint").onclick=()=>{ if(!avWarn()) return; window.print() };

function avShow(){
  if(!AV){ AV=store.get("av_draft")||avBlank(store.get("oferta_brand_last")||"nmc"); avRenderAll() }
  if(framed){ $("avPdf").hidden=$("avDoc").hidden=$("avPrint").hidden=true }
}
