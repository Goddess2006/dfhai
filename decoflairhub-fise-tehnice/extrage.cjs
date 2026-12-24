// Extrage grafica vectorială din PDF-urile originale (pdftocairo -svg) în assets/*.svg.
const {chromium}=require('playwright'),{execFileSync:x}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const D=__dirname,K=72/110,tmp=fs.mkdtempSync(path.join(os.tmpdir(),'fise-'));
const MAN='noel-marquet-6-flexible-elements-installation-manual-en.pdf',TDS='noel-marquet-tds-arstyl-flex-wallstyl-flex-en-de-fr-nl.pdf';
const SERIE={arstyl:'noelmarquet-tds-arstyl-en-de-fr-nl-a4-2023-05-screen.pdf',wallstyl:'noel-marquet-tds-wallstyl-en-de-fr-nl.pdf',negru:'noelmarquet-tds-wallstyl-finished-black-en-de-fr-nl-a4-2023-05-screen-1.pdf',
 nomastyl:'noelmarquet-tds-nomastyl-en-de-fr-nl-a4-2023-05-screen.pdf','adefix-plus':'noelmarquet-tds-adefix-plus-en-de-fr-nl-a4-2023-05-screen.pdf',adefix:'noelmarquet-tds-adefix-en-it-es-pt-a4-2023-05-screen-2.pdf'};
const MANUALE={'manual5':['noel-marquet-5-lighting-profiles-installation-manual-en.pdf',14],'manual7':['noel-marquet-7-decorative-elements-installation-manual-en.pdf',5]};
// pictograme noi: [document, pagină, marginea de sus a cercului în pt]
const IC={'ic-element':['arstyl',1,206.4],'ic-foc':['arstyl',2,62.4],'ic-absorbtie':['arstyl',2,200],'ic-suport':['arstyl',2,502.4],'ic-apa':['wallstyl',1,306.9],'ic-soc':['wallstyl',1,357.5],'ic-reciclare':['wallstyl',1,408.9],'ic-soc-negru':['negru',1,400.4],
 'ic-elastic':['adefix-plus',1,264.5],'ic-interior':['adefix-plus',1,321.1],'ic-timp':['adefix-plus',1,377.7],'ic-culoare':['adefix-plus',1,581.6],'ic-corectie':['adefix-plus',2,38.1],'ic-uscare':['adefix-plus',2,94.7],'ic-ambalaj':['adefix-plus',2,357.7],'ic-curatare':['adefix-plus',3,281.7]};
const ic=(p,y0)=>[p,51*K,(y0-3)*K,63*K,65*K];           // icoanele rotunde din fișa tehnică
const R={
 'tds-antet':[1,28,28,540,124],
 'ic-profil':ic(1,290),'ic-lupa':ic(1,368),'ic-pensula':ic(1,446),'ic-lipire':ic(1,524),'ic-material':ic(1,677),
 'ic-densitate':ic(1,774),'ic-duritate':ic(1,891),'ic-termometru':ic(1,988),'ic-cov':ic(1,1069),'ic-toxic':ic(1,1153),
 'ic-deseuri':ic(2,57),'ic-raza':ic(2,425),'ic-fierastrau':ic(2,1020),
 'ic-montaj':ic(3,83),'ic-finisaj':ic(3,257),'ic-depozit':ic(3,427),
 'sch-cornise':[2,246,179,71,121],'sch-panouri':[2,222,308,136,133],'sch-perete':[2,459,182,68,63],
 'made-in-belgium':[4,50,722,120,82],'lrqa':[4,203,735.5,74,79.5],'nmc':[4,493,768,75,47]};
(async()=>{
 const b=await chromium.launch(),pg=await b.newPage({viewport:{width:600,height:850}});
 const load=async(pdf,n)=>{const f=path.join(tmp,'p.svg');x('pdftocairo',['-svg','-f',n,'-l',n,path.join(D,'surse',pdf),f]);
  await pg.setContent('<body style="margin:0">'+fs.readFileSync(f,'utf8').replace(/<\?xml.*?\?>/,''));
  // desface grupurile de text, ca fiecare literă să poată fi filtrată separat
  await pg.evaluate(()=>{const s=document.querySelector('svg');for(const g of [...s.children]){if(g.tagName==='g'&&g.querySelector(':scope > use[*|href^="#glyph"]')){for(const u of [...g.children]){const c=g.cloneNode(false);c.append(u);s.insertBefore(c,g)}g.remove()}}})};
 const pick=(box,mode)=>pg.evaluate(([X,Y,W,H,mode])=>{
  const s=document.querySelector('svg'),keep=[];
  for(const e of s.children){if(e.tagName==='defs')continue;const r=e.getBoundingClientRect(),gl=/#glyph/.test(e.innerHTML);
   if(mode==='manual1'){if(gl&&r.top>700&&r.top<778)continue}
   else if(mode==='manual2'){if(gl&&!(r.top<66||(r.right<285&&r.top<500)||(r.top>815&&r.right<310)))continue}
   else if(mode==='coperta'){if(gl&&!(r.left>570||r.top>776))continue}
   else if(mode==='pagina'){if(gl&&!(r.top>815&&r.left>286&&r.right<312))continue}
   else if(!(r.width+r.height>0&&r.left>=X-.5&&r.top>=Y-.5&&r.right<=X+W+.5&&r.bottom<=Y+H+.5))continue;
   keep.push(e.outerHTML)}
  let out=keep.join('\n'),defs='',seen=new Set(),q=[out];
  while(q.length){for(const m of q.pop().matchAll(/(?:url\(["']?|href=")#([^)"']+)/g)){if(seen.has(m[1]))continue;seen.add(m[1]);const d=s.querySelector('[id="'+m[1]+'"]');if(d){defs+=d.outerHTML;q.push(d.outerHTML)}}}
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="${X} ${Y} ${W} ${H}" width="${W}pt" height="${H}pt"><defs>${defs}</defs>${out}</svg>`},[...box,mode]);
 const save=(n,v)=>{fs.writeFileSync(path.join(D,'assets',n+'.svg'),v);console.log(n,v.length)};
 for(const n of [1,2]){await load(MAN,n);save('manual-fundal-'+n,await pick([0,0,595.276,841.89],'manual'+n))}
 let cur=0;for(const [k,[p,...box]] of Object.entries(R)){if(p!==cur){await load(TDS,p);cur=p}save(k,await pick(box,''))}
 for(const [k,f] of Object.entries(SERIE)){await load(f,1);save('antet-'+k,await pick([28,28,543,139.4],''))}
 for(const [k,[d,p,y]] of Object.entries(IC)){await load(SERIE[d],p);save(k,await pick([33.2,y-1.6,41.2,42.5],''))}
 for(const [k,[f,n]] of Object.entries(MANUALE))for(let i=1;i<=n;i++){await load(f,i);save(k+'-'+i,await pick([0,0,595.276,841.89],i===1?'coperta':'pagina'))}
 await b.close()})();
