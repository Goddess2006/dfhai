const fs=require('fs'),assert=require('node:assert/strict'),crypto=require('crypto');
const X=require('../nmc-calculator-oferta/data/lib/xlsx.full.min.js');
const root=__dirname+'/';
const read=(p,vba=false)=>X.read(fs.readFileSync(root+p),{type:'buffer',bookVBA:vba});
const old=read('surse/Listare-Altex-NMC-original.xlsx');const out=read('out/Listare-Altex-NMC-noul-sablon.xlsm',true);const template=read('surse/Sablon-Altex-plinte-original.xlsm',true);const annex=read('out/Anexa-Altex-continut-integral-si-verificari.xlsx');
const source=X.utils.sheet_to_json(old.Sheets['Listare produse'],{header:1,defval:null});
const target=out.Sheets['Creare produse'];
for(let i=1;i<source.length;i++){
 const s=source[i],r=i+5;
 assert.equal(target['C'+r].v,s[2]);assert.equal(target['C'+r].t,'s');assert.equal(target['D'+r].v,s[5]);assert.equal(target['E'+r].v,s[11]);assert.equal(target['AR'+r].v,s[25]);assert.equal(target['AV'+r].v,s[27]);assert.equal(target['AY'+r].v,s[0]);assert.equal(target['AZ'+r].v,s[29]);assert(!target['AW'+r]?.v);assert(!target['BA'+r]?.v);
}
assert.equal(out.SheetNames.length,2);assert.equal(annex.SheetNames.length,8);
for(const name of old.SheetNames)assert.deepEqual(X.utils.sheet_to_json(old.Sheets[name],{header:1,defval:null}),X.utils.sheet_to_json(annex.Sheets[name],{header:1,defval:null}));
assert(out.vbaraw&&template.vbaraw);assert.equal(crypto.createHash('sha256').update(out.vbaraw).digest('hex'),crypto.createHash('sha256').update(template.vbaraw).digest('hex'));
console.log('Verificare independentă SheetJS: 24 produse; titluri/HTML/EAN-text/prețuri/TVA/stocuri identice; 6 foi sursă intacte în anexă; VBA identic; 2 foi în XLSM.');
