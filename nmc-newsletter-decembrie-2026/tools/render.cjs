// NODE_PATH=/path/to/node_modules node tools/render.cjs
const {chromium}=require('playwright');
const {PNG}=require('pngjs');const {GIFEncoder,quantize,applyPalette}=require('gifenc');
const fs=require('fs');const path=require('path');
const root=path.resolve(__dirname,'..');
// Floyd–Steinberg dithering during GIF encoding keeps photographs smooth at 256 colors.
function dither(rgba,w,h,palette){
 const data=new Float32Array(w*h*3);for(let i=0;i<w*h;i++){data[i*3]=rgba[i*4];data[i*3+1]=rgba[i*4+1];data[i*3+2]=rgba[i*4+2];}
 const out=new Uint8Array(w*h),cache=new Map();
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const pos=y*w+x,o=pos*3;const v=[0,1,2].map(c=>Math.max(0,Math.min(255,Math.round(data[o+c]))));
  const key=(v[0]>>2)*4096+(v[1]>>2)*64+(v[2]>>2);let best=cache.get(key);
  if(best===undefined){let min=Infinity;for(let i=0;i<palette.length;i++){const p=palette[i];const d=(v[0]-p[0])**2+(v[1]-p[1])**2+(v[2]-p[2])**2;if(d<min){min=d;best=i;}}cache.set(key,best);}
  out[pos]=best;
  for(let c=0;c<3;c++){const e=v[c]-palette[best][c];if(x+1<w)data[o+3+c]+=e*7/16;if(y+1<h){if(x>0)data[o+w*3-3+c]+=e*3/16;data[o+w*3+c]+=e*5/16;if(x+1<w)data[o+w*3+3+c]+=e/16;}}
 }
 return out;
}
(async()=>{
const b=await chromium.launch({args:['--no-sandbox']});
const p=await b.newPage({viewport:{width:640,height:480},deviceScaleFactor:1});
const img=name=>'data:image/jpeg;base64,'+fs.readFileSync(path.join(root,'assets',name)).toString('base64');
await p.setContent(`<html><style>*{box-sizing:border-box}body{margin:0;width:640px;height:480px;background:#F2ECE3}.ph{position:absolute;inset:0;width:640px;height:480px;object-fit:cover}#b{object-position:30% 65%;transform:scale(1.3)}#c{object-position:center}.label{position:absolute;left:20px;bottom:20px;padding:10px 14px;font:700 11px Arial;letter-spacing:1px;background:#123A2A;color:#F2ECE3}</style><img id="a" class="ph" src="${img('wl1-3.jpg')}"><img id="b" class="ph" src="${img('wl1-3.jpg')}" style="opacity:0"><img id="c" class="ph" src="${img('wl1-1.jpg')}" style="opacity:0"><div class="label" id="label">AMBIENTUL / WL1</div></html>`);
await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
const gif=GIFEncoder();let frames=0;
async function frame(a,b,c,delay,label){
 await p.evaluate(v=>{['a','b','c'].forEach((id,i)=>document.getElementById(id).style.opacity=v[i]);document.getElementById('label').textContent=v[3]},[a,b,c,label]);
 const png=PNG.sync.read(await p.screenshot());const palette=quantize(png.data,256);const index=dither(png.data,png.width,png.height,palette);
 gif.writeFrame(index,png.width,png.height,{palette,delay,repeat:0});frames++;
 if(frames===1)await p.screenshot({path:path.join(root,'assets','chenare-primul-cadru.jpg'),type:'jpeg',quality:90});
}
await frame(1,0,0,2400,'AMBIENTUL / WL1');
for(let i=1;i<=5;i++)await frame(1,i/5,0,100,'DETALIUL / WL1');
await frame(1,1,0,2000,'DETALIUL / WL1');
for(let i=1;i<=5;i++)await frame(1,1,i/5,100,'PROFILUL / WL1');
await frame(1,1,1,2200,'PROFILUL / WL1');
for(let i=1;i<=5;i++)await frame(1,1-i/5,1-i/5,100,'AMBIENTUL / WL1');
gif.finish();fs.writeFileSync(path.join(root,'assets','chenare-ambient-produs.gif'),gif.bytes());
if(gif.bytes().length>=5*1024*1024)throw Error('GIF exceeds Brevo 5MB');
await p.close();
const qa={gif:{frames,bytes:gif.bytes().length,width:640,height:480},viewports:[]};
for(const w of [900,390,320]){
const page=await b.newPage({viewport:{width:w,height:1000},deviceScaleFactor:1});
const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('file://'+path.join(root,'out','newsletter-preview.html'),{waitUntil:'networkidle'});
await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
const state=await page.evaluate(()=>({images:document.images.length,broken:[...document.images].filter(i=>!i.naturalWidth).length,overflow:document.documentElement.scrollWidth>innerWidth,scripts:document.scripts.length,links:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}));
if(state.broken||state.overflow||state.scripts||errors.length)throw Error(JSON.stringify({w,state,errors}));
await page.screenshot({path:path.join(root,'out',w===900?'preview-desktop.png':'preview-mobile-'+w+'.png'),fullPage:true});
qa.viewports.push({width:w,...state,errors});await page.close();
}
fs.writeFileSync(path.join(root,'out','verification.json'),JSON.stringify(qa,null,2));
console.log(JSON.stringify({gif:qa.gif,viewports:qa.viewports.map(v=>({width:v.width,images:v.images,overflow:v.overflow,broken:v.broken}))}));
await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
