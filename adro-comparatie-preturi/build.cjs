// Build a LOCAL attachment with historical costs. Inputs and outputs are gitignored.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const X=require('../nmc-calculator-oferta/data/lib/xlsx.full.min.js');
const H=require('./history.js');
const source=process.argv[2];if(!source)throw Error('Usage: node build.cjs /path/to/old-dedeman.xls');
const bytes=fs.readFileSync(source),warnings=[];const log=console.log,warn=console.warn,error=console.error;console.log=console.warn=console.error=(...a)=>warnings.push(a.join(' '));
let book;try{book=X.read(bytes,{type:'buffer',cellDates:true});}finally{console.log=log;console.warn=warn;console.error=error;}
const old=H.oldPrices(X.utils.sheet_to_json(book.Sheets[book.SheetNames[0]],{header:1,defval:null}));
old.source={filename:path.basename(source),sha256:crypto.createHash('sha256').update(bytes).digest('hex'),sheet:book.SheetNames[0],parserWarnings:warnings.length};
if(old.issues.length)throw Error(old.issues.join('\n'));
const inlineScript=s=>s.replace(/<\/script/gi,'<\\/script');
const insert=(text,marker,value)=>text.split(marker).join(value);
let html=fs.readFileSync(path.join(__dirname,'template.html'),'utf8');
html=insert(html,'<script data-keep src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>','<script data-keep>'+inlineScript(fs.readFileSync(path.join(__dirname,'../nmc-calculator-oferta/data/lib/xlsx.full.min.js'),'utf8'))+'</script>');
html=insert(html,'<script data-keep src="history.js"></script>','<script data-keep>'+fs.readFileSync(path.join(__dirname,'history.js'),'utf8')+'</script>');
const fallback={source_only:true,synced_at:null,rows:Object.keys(old.rows).map(cod=>({cod,cat:H.category(cod),dim:'',nmc:null,ded:null,hornbach:null,brico:null}))};
const safe=x=>JSON.stringify(x).replace(/</g,'\\u003c');
html=insert(html,'<!--PRIVATE_HISTORY-->','<script data-keep>window.__ADRO_OLD_ACH__='+safe(old)+';if(!window.claude&&!window.__ADRO_DATA__)window.__ADRO_DATA__='+safe(fallback)+';</script>');
fs.mkdirSync(path.join(__dirname,'local'),{recursive:true});
fs.writeFileSync(path.join(__dirname,'local','Comparatie-preturi-ADRO.html'),html);
fs.writeFileSync(path.join(__dirname,'local','achizitie-veche.json'),JSON.stringify(old,null,2));
fs.copyFileSync(source,path.join(__dirname,'local','dedeman-anterior-lunii-oct.xls'));
console.log(JSON.stringify({totalRows:old.totalRows,positivePrices:old.positiveCount,adroCodes:Object.keys(old.rows).length,issues:old.issues.length,parserMetadataWarnings:warnings.length,output:'local/Comparatie-preturi-ADRO.html'}));
