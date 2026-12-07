(function(root){
'use strict';
const norm=v=>String(v??'').trim().toUpperCase().replace(/\s+/g,'');
const num=v=>{
 if(typeof v==='number')return Number.isFinite(v)?v:null;
 let s=String(v??'').trim().replace(/\s|lei|ron/gi,'');if(!s||s==='—')return null;
 if(s.includes(','))s=s.replace(/\./g,'').replace(',','.');
 const n=Number(s);return Number.isFinite(n)?n:null;
};
const positive=v=>{const n=num(v);return n>0?n:null;};
const ratio=(a,b)=>a!=null&&b>0?a/b-1:null;
function oldPrices(matrix){
 const h=matrix[0].map(v=>String(v??'').trim().toLowerCase());
 for(const field of ['cod','pretfaratva','pretcutva','cotatva','um'])if(!h.includes(field))throw Error('Lipsește coloana '+field);
 const records={},issues=[];let positiveCount=0;
 matrix.slice(1).forEach((row,index)=>{
  const r=Object.fromEntries(h.map((k,i)=>[k,row[i]]));const fara=positive(r.pretfaratva);if(fara==null)return;positiveCount++;
  const cod=norm(r.cod);if(!/^(NA|NS|NC|NCL|NCB)\d+[A-Z]*$/.test(cod))return;
  if(records[cod])throw Error('Cod duplicat în lista veche: '+cod);
  if(num(r.codval)!==0||String(r.numeval).trim().toUpperCase()!=='LEU')throw Error('Monedă neconfirmată pentru '+cod);
  const um=String(r.um??'').trim().toUpperCase();if(!um)throw Error('Unitate lipsă pentru '+cod);
  const tva=num(r.cotatva),cu=positive(r.pretcutva);if(tva==null||cu==null)throw Error('TVA/preț cu TVA lipsă: '+cod);
  if(Math.abs(cu-fara*(1+tva/100))>.021)issues.push(cod+': diferență preț cu/fără TVA');
  records[cod]={fara,cu,tva,um,sourceRow:index+2,codpr:String(r.codpr??''),name:String(r.denumire??'').trim()};
 });
 return {rows:records,positiveCount,totalRows:matrix.length-1,issues,period:'Anterior lunii octombrie (conform utilizatorului)'};
}
function metrics(r,current,old){
 const cod=norm(r.cod);const a=current?.rows?.[cod];const b=old?.rows?.[cod];
 const unitOK=!!b&&b.um===(r.um||a?.um||'BUC');
 const oldF=positive(b?.fara),newF=positive(a?.fara),oldShelf=positive(r.ded_2610),newShelf=positive(r.ded);
 const newCu=positive(a?.cu)??(newF!=null&&num(current?.cota_tva)!=null?newF*(1+Number(current.cota_tva)/100):null);
 return {ach_fara:newF,ach_cu:newCu,old_ach_fara:oldF,old_ach_cu:positive(b?.cu),old_um:b?.um||null,buy_delta:unitOK&&oldF!=null&&newF!=null?newF-oldF:null,buy_growth:unitOK?ratio(newF,oldF):null,old_ded:oldShelf,shelf_delta:oldShelf!=null&&newShelf!=null?newShelf-oldShelf:null,shelf_growth:ratio(newShelf,oldShelf),adaos:ratio(newShelf,newCu),adaos_lei:newShelf!=null&&newCu!=null?newShelf-newCu:null};
}
function importComparison(matrix){
 const canonical=v=>String(v??'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
 const h=matrix[0].map(canonical);const find=(...names)=>names.map(n=>h.indexOf(canonical(n))).find(i=>i>=0)??-1;
 const code=find('Cod'),cat=find('Categorie'),dim=find('Dimensiuni (mm)'),f=find('Achiziție Dedeman fără TVA'),c=find('Achiziție cu TVA');
 const ded=find('Dedeman (lei)','Preț raft Dedeman','Dedeman'),oldDed=find('Preț raft Dedeman 26.10.2026','Dedeman 26.10.2026');
 if(code<0||ded<0)throw Error('Exportul trebuie să conțină coloanele Cod și Dedeman.');
 if(f<0)throw Error('Exportă din pagina live cu „Achiziție și adaos Dedeman” bifat. Lipsesc prețurile noi de achiziție.');
 const seen=new Set(),rows=[],ach={rows:{},data:'Export Excel furnizat de utilizator',cota_tva:21};
 matrix.slice(1).forEach((row,i)=>{
  const cod=norm(row[code]);if(!cod)return;if(seen.has(cod))throw Error('Cod duplicat în export: '+cod);seen.add(cod);
  const r={cod,cat:row[cat]||category(cod),dim:row[dim]||'',ded:positive(row[ded]),ded_2610:oldDed>=0?positive(row[oldDed]):null};
  for(const k of ['nmc','hornbach','brico']){const col=find(k+' (lei)',k);r[k]=col>=0?positive(row[col]):null;}
  const fara=positive(row[f]),cu=c>=0?positive(row[c]):null;
  if(fara!=null)ach.rows[cod]={fara,cu:cu??fara*1.21};
  rows.push(r);
 });
 if(!rows.length)throw Error('Exportul nu conține articole.');
 return {data:{rows,synced_at:null,source_only:false,imported:true,sourceDate:'Data exportului nu este inclusă în tabel'},ach};
}
function snapshotJSON(text,name){
 const pattern=new RegExp('window\\.'+name+'\\s*=\\s*(?=\\{)','g');const matches=[...text.matchAll(pattern)];if(!matches.length)return null;let start=matches.at(-1).index+matches.at(-1)[0].length;
 if(text[start]!=='{')throw Error('Exportul nu include un obiect JSON pentru '+name);
 let depth=0,quote=false,escape=false;
 for(let i=start;i<text.length;i++){
  const ch=text[i];if(quote){if(escape)escape=false;else if(ch==='\\')escape=true;else if(ch==='"')quote=false;continue;}
  if(ch==='"')quote=true;else if(ch==='{')depth++;else if(ch==='}'&&--depth===0)return JSON.parse(text.slice(start,i+1));
 }
 throw Error('Date JSON incomplete în export.');
}
function importSnapshot(text){
 const data=snapshotJSON(text,'__ADRO_DATA__'),ach=snapshotJSON(text,'__ADRO_ACH__');
 if(!Array.isArray(data?.rows)||!data.rows.length)throw Error('HTML-ul nu conține prețurile. Folosește butonul „Descarcă pagina HTML” din pagina live, după încărcare.');
 if(!ach?.rows)throw Error('Lipsesc prețurile noi de achiziție. Bifează achiziția înainte de exportul HTML.');
 const seen=new Set();for(const r of data.rows){r.cod=norm(r.cod);if(seen.has(r.cod))throw Error('Cod duplicat în HTML: '+r.cod);seen.add(r.cod);}
 return {data:{...data,source_only:false,imported:true},ach};
}
function category(code){return code.startsWith('NCB')?'Cheie de boltă':code.startsWith('NCL')?'Colțar':code.startsWith('NA')?'Ancadrament':code.startsWith('NS')?'Solbanc':'Cornișă';}
const api={norm,num,positive,ratio,oldPrices,metrics,importComparison,importSnapshot,category};
if(typeof module!=='undefined')module.exports=api;else root.ADROHistory=api;
})(typeof window!=='undefined'?window:globalThis);
