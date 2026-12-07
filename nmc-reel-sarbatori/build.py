"""Mini reel NMC România: „Sărbători liniștite”, v2 în stilul bannerelor NMC de sărbători. Instagram/Facebook Reels + TikTok, 1080x1920, 14 s.

Fotografie reală: livingul ivoriu cu chenare (biblioteca Codex `decoflair-inspiratie-50`, 01), în lumină de zi.
1. Camera goală, lumina ferestrei pe perete. Pe cornișă crește o ghirlandă de brad cu funde ivorii.
2. În fața chenarului mare se ridică un brad natural (desenat ac cu ac), cu globuri mate ivoriu, salvie și verde.
3. Lumina se lasă spre seară; luminițele se aprind de jos în sus, pe brad și pe ghirlandă; vârful se aprinde.
4. Pe panoul ivoriu de jos (ca la bannerul de mobil): nmc · Crăciun 2026, apoi Sărbători liniștite. · nmcromania.ro.
Stil NMC (Inter, verde pădure pe ivoriu, fără auriu, fără fundal închis), complet diferit de reel-ul Deco&Flair.
Rulare: python3 build.py && node render.cjs
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
TOTAL = 14.0
PH = 1200                      # înălțimea fotografiei; dedesubt e panoul ivoriu
BOX = (365, 40, 1065, 818)     # decupaj din sursa 1122x1402, proporție 1080:1200
S = 1080 / (BOX[2] - BOX[0])

src = Image.open(REPO / "decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png").convert("RGB").crop(BOX)
src.resize((1350, 1500), Image.LANCZOS).save(ROOT / "assets/living-ivoriu-reel.jpg", quality=90)
P = lambda x, y: ((x - BOX[0]) * S, (y - BOX[1]) * S)
CX, TY = P(715, 205); GY = P(0, 148)[1]

HTML = r"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#EFE7DB;color:#123A2A;font-family:Inter,sans-serif}
#phw{position:absolute;left:0;top:0;width:1080px;height:__PH__px;overflow:hidden}
#ph{position:absolute;inset:0;background:url(../assets/living-ivoriu-reel.jpg) 50% 50%/cover;transform-origin:50% 30%}
#dusk{position:absolute;inset:0;background:linear-gradient(180deg,rgba(70,48,30,.55),rgba(40,30,22,.35));mix-blend-mode:multiply;opacity:0}
canvas{position:absolute;left:0;top:0;width:1080px;height:__PH__px}
#pan{position:absolute;left:0;right:0;top:__PH__px;height:1920px;background:#EFE7DB;box-shadow:0 -24px 60px rgba(18,58,42,.22)}
.tx{position:absolute;left:0;right:0;text-align:center;opacity:0}
.logo{position:absolute;left:50%;height:48px;transform:translateX(-50%);filter:brightness(0) saturate(100%) invert(17%) sepia(26%) saturate(1100%) hue-rotate(108deg) brightness(92%)}
.k{font-size:24px;font-weight:500;letter-spacing:.42em;text-transform:uppercase;color:#3F6E55}
.h{font-size:128px;font-weight:300;line-height:1;letter-spacing:-.03em;color:#123A2A}
.h b{font-weight:500;color:#1C5A40}
.s{font-size:30px;color:#2C4A3B;line-height:1.45}
.u{display:inline-block;font-size:24px;font-weight:600;letter-spacing:.16em;color:#F4EEE4;background:#1C5A40;border-radius:999px;padding:20px 44px}
</style></head><body>
<div id="phw"><div id="ph"></div><div id="dusk"></div><canvas id="c"></canvas></div>
<div id="pan">
 <div class="tx" id="lg" style="top:62px;height:48px"><img class="logo" src="../assets/nmc-logo-alb.png"></div>
 <div class="tx k" style="top:150px">Crăciun 2026</div>
 <div class="tx h" style="top:206px">Sărbători<br><b>liniștite.</b></div>
 <div class="tx s" style="top:500px">Vă mulțumim pentru încrederea din 2026.<br>Lumină, liniște și oameni dragi aproape.</div>
 <div class="tx" id="url" style="top:620px"><span class="u">nmcromania.ro</span></div>
</div>
<script>
const TOTAL=__TOTAL__; window.TOTAL=TOTAL; const W=1080,H=__PH__;
const $=s=>document.querySelector(s);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), out=x=>1-Math.pow(1-cl(x),3);
const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}, seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.9,dist=26,blur=8){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;el.style.filter=`blur(${(1-k)*blur}px)`;}
let SEED=1; function q(){SEED++;const x=Math.sin(SEED*91.7+17.3)*43758.5453;return x-Math.floor(x)}
const hsl=(h,s,l,a=1)=>`hsla(${h},${s}%,${l}%,${a})`;
function mk(){const c=document.createElement('canvas');c.width=W;c.height=H;return [c,c.getContext('2d')]}
function sprig(g,x0,y0,ang,len,nl,light,k,droop){
  const n=Math.max(4,Math.round(len/(2.4*k))),P=[];
  for(let i=0;i<=n;i++){const t=i/n;P.push([x0+Math.cos(ang)*len*t,y0+Math.sin(ang)*len*t+droop*len*t*t]);}
  g.lineCap='round';g.strokeStyle=hsl(28,22,Math.max(7,light*.55));g.lineWidth=1.2*k;
  g.beginPath();g.moveTo(P[0][0],P[0][1]);for(const p of P)g.lineTo(p[0],p[1]);g.stroke();
  for(let i=1;i<=n;i++){const t=i/n,[x,y]=P[i],[px,py]=P[i-1],da=Math.atan2(y-py,x-px);
    const L=nl*(.5+.5*Math.sin(Math.PI*Math.min(1,t*.9+.12)))*(.8+.4*q());
    for(const s of [-1,1]){const a=da+s*(.7+.4*q());g.strokeStyle=hsl(138+q()*18,18+q()*14,Math.max(4,light+(q()-.5)*9+t*6));
      g.lineWidth=(.85+q()*.55)*k;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*L,y+Math.sin(a)*L);g.stroke();}
    if(q()<.55){const a=da+(q()-.5)*1.4;g.strokeStyle=hsl(110+q()*30,16+q()*10,Math.min(44,light+9+q()*7));g.lineWidth=.8*k;
      g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*L*.75,y+Math.sin(a)*L*.75-L*.15);g.stroke();}}
  return P;}
function bulb(g,x,y,s,a){if(a<=.01)return;g.globalCompositeOperation='lighter';
  let gr=g.createRadialGradient(x,y,0,x,y,s*5);gr.addColorStop(0,`rgba(255,210,140,${.15*a})`);gr.addColorStop(1,'rgba(255,190,110,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,s*5,0,7);g.fill();
  gr=g.createRadialGradient(x,y,0,x,y,s*1.7);gr.addColorStop(0,`rgba(255,253,244,${a})`);gr.addColorStop(.45,`rgba(255,226,165,${.85*a})`);gr.addColorStop(1,'rgba(255,200,120,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,s*1.7,0,7);g.fill();g.globalCompositeOperation='source-over';}
function dark(g,x,y,s){g.fillStyle='rgba(235,228,205,.55)';g.beginPath();g.arc(x,y,s*.75,0,7);g.fill();} // bec stins
const BALLS=[['#fffdf7','#eae1cf','#a89a82'],['#dfe9d8','#9fb89c','#4e6a52'],['#6c967a','#2f5a42','#11301f'],['#fbf6ec','#e6dccb','#b3a58d'],['#f2efe6','#cfd8c6','#7d917c']];
function ball(g,x,y,r,c,k){g.strokeStyle='rgba(70,60,45,.55)';g.lineWidth=.9*k;g.beginPath();g.moveTo(x,y-r*2.4);g.lineTo(x,y-r);g.stroke();
  g.fillStyle='#c9bda6';g.fillRect(x-r*.22,y-r*1.14,r*.44,r*.3);
  g.save();g.shadowColor='rgba(10,30,20,.45)';g.shadowBlur=r*.8;g.shadowOffsetY=r*.25;
  const gr=g.createRadialGradient(x-r*.4,y-r*.42,r*.05,x,y,r*1.05);gr.addColorStop(0,c[0]);gr.addColorStop(.55,c[1]);gr.addColorStop(1,c[2]);
  g.fillStyle=gr;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore();
  g.fillStyle='rgba(255,238,205,.6)';g.beginPath();g.ellipse(x-r*.36,y-r*.4,r*.17,r*.1,-.6,0,7);g.fill();}
function bow(g,x,y,s,k){const C=(a,b)=>{const gr=g.createLinearGradient(x-s*1.4,y-s,x+s*1.4,y+s);gr.addColorStop(0,a);gr.addColorStop(1,b);return gr};
  g.save();g.shadowColor='rgba(20,30,20,.35)';g.shadowBlur=s*.5;g.shadowOffsetY=s*.15;g.fillStyle=C('#f7f1e6','#cbbda6');
  for(const d of [-1,1]){g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+d*s*.6,y+s*.9,x+d*s*1.2,y+s*2.6,x+d*s*.9,y+s*3.2);
    g.lineTo(x+d*s*.55,y+s*2.85);g.lineTo(x+d*s*.4,y+s*3.3);g.bezierCurveTo(x+d*s*.5,y+s*2.2,x+d*s*.2,y+s*.9,x,y);g.fill();}
  g.fillStyle=C('#fbf7ef','#c2b39a');
  for(const d of [-1,1]){g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+d*s*.5,y-s*1.0,x+d*s*1.6,y-s*1.1,x+d*s*1.5,y-s*.15);
    g.bezierCurveTo(x+d*s*1.45,y+s*.55,x+d*s*.6,y+s*.4,x,y);g.fill();}
  g.restore();g.fillStyle='#e9dfcd';g.beginPath();g.ellipse(x,y,s*.32,s*.38,0,0,7);g.fill();}
// ---- straturi statice, desenate o singură dată
const T={cx:__CX__,ty:__TY__,r:480,k:2.25}; T.by=T.ty+1000;
const [tree,tg]=mk(), TL=[];
(function(){SEED=9;const k=T.k,Ht=T.by-T.ty,tiers=Math.round(Ht/(11*k)),B=[];
  for(let i=0;i<tiers;i++){const u=i/tiers,y=T.by-u*Ht;if(y>H+T.r*.3)continue;const rad=T.r*(Math.pow(1-u,1.05)*.94+.02),nb=Math.round(7+14*(1-u));
    for(let j=0;j<nb;j++){const a=j/nb*Math.PI*2+q()*.8+i*2.4;B.push({a,z:Math.cos(a),y:y+(q()-.5)*9*k,L:rad*(.78+.32*q()),u});}}
  B.sort((p,o)=>p.z-o.z);
  tg.fillStyle='rgba(8,26,16,.92)';tg.beginPath();tg.moveTo(T.cx,T.ty+8*k);
  for(let i=0;i<=40;i++){const u=i/40;tg.lineTo(T.cx+T.r*(Math.pow(u,1.05)*.8+.03)*(.92+.1*Math.sin(i*2.7)),T.ty+u*Ht);}
  for(let i=40;i>=0;i--){const u=i/40;tg.lineTo(T.cx-T.r*(Math.pow(u,1.05)*.8+.03)*(.92+.1*Math.cos(i*3.1)),T.ty+u*Ht);}tg.fill();
  for(const b of B){const sx=Math.sin(b.a),ex=sx*b.L,ey=b.z*b.L*.22+b.L*.18,len=Math.hypot(ex,ey),ang=Math.atan2(ey,ex);
    const light=6+15*Math.pow((b.z+1)/2,1.4)-sx*5+b.u*3,nl=(10-3.5*b.u)*k;
    const P=sprig(tg,T.cx+sx*3*k,b.y,ang,len,nl,light,k,.12),tip=P[P.length-1];
    for(let m=0;m<(b.z>.2?4:2);m++){const aa=(sx>=0?0:Math.PI)+(q()-.5)*2.6+(b.z>.2?(q()-.5)*2:0);
      sprig(tg,tip[0]-(ex/len||0)*len*.25,tip[1]-(ey/len||0)*len*.25,aa*.5+ang*.5+(q()-.5)*1.4,T.r*(.16+.1*q())*(1-.85*b.u),nl*.85,light+3,k,.25);}
    for(const f of [.45,.7]){const p=P[Math.floor(f*(P.length-1))];for(const s of [-1,1])sprig(tg,p[0],p[1],ang+s*(.55+.3*q()),len*.3*(.8+.4*q())+6*k,nl*.8,light+1,k,.2);}
    if(q()<(b.z>0?.5:b.z>-.5?.22:0)){const p=P[Math.floor((.6+.4*q())*(P.length-1))];TL.push([p[0]+(q()-.5)*8*k,p[1]+(q()-.5)*8*k,.3+.7*(b.z+1)/2,q()*6.3]);}
    if(b.z>-.1&&q()<.2)ball(tg,tip[0]-(ex/len||0)*len*.12,tip[1]+T.r*.035,T.r*(.05+.02*q()),BALLS[Math.floor(q()*BALLS.length)],k);}
  tg.globalCompositeOperation='source-atop';const sh=tg.createLinearGradient(T.cx-T.r,0,T.cx+T.r,0);
  sh.addColorStop(0,'rgba(255,236,200,.10)');sh.addColorStop(.5,'rgba(0,0,0,0)');sh.addColorStop(1,'rgba(5,18,10,.35)');tg.fillStyle=sh;tg.fillRect(0,0,W,H);
  tg.globalCompositeOperation='source-over';})();
const [tsh,tshg]=mk(); tshg.filter=`blur(${T.r*.12}px)`; tshg.drawImage(tree,T.r*.16,T.r*.05); tshg.filter='none'; tshg.globalCompositeOperation='source-in'; tshg.fillStyle='rgba(45,32,20,.34)'; tshg.fillRect(0,0,W,H);
// ghirlanda
const [gar,gg]=mk(), GL=[], BW=[]; const GY=__GY__, gk=1.6;
(function(){SEED=5;const x0=-60,x1=W+60,sw=W/2.6,sag=46;const Y=x=>y0(x);function y0(x){const f=(((x-x0)/sw)%1+1)%1;return GY+sag*Math.sin(Math.PI*f)}
  for(let x=x0;x<=x1;x+=2.6*gk){if(q()<.55)continue;const a=(q()<.5?0:Math.PI)+(q()-.5)*1.6+.5;sprig(gg,x,Y(x),a,(18+14*q())*gk,7.5*gk,12+14*q(),gk*.8,.35);}
  for(let x=x0+6*gk;x<x1;x+=19*gk)GL.push([x,Y(x)+(q()-.3)*9*gk,1,q()*6.3]);
  for(let i=0;i*sw+x0<=x1;i++)BW.push(x0+i*sw);})();
const [gsh,gshg]=mk(); gshg.filter='blur(10px)'; gshg.globalAlpha=.45; gshg.drawImage(gar,6,12); gshg.filter='none'; gshg.globalAlpha=1; gshg.globalCompositeOperation='source-in'; gshg.fillStyle='rgba(45,32,20,.3)'; gshg.fillRect(0,0,W,H);
const [bws,bg]=mk(); for(const x of BW) bow(bg,x,GY+3,15,1.6);
const C=$('#c'); C.width=W; C.height=H; const g=C.getContext('2d'); const [tmp,mg]=mk();
// dezvăluire cu margine moale: pe x (ghirlandă) sau pe y (brad, de jos în sus)
function reveal(src,shadow,p,axis,soft){mg.clearRect(0,0,W,H);mg.globalCompositeOperation='source-over';
  if(shadow)mg.drawImage(shadow,0,0);mg.drawImage(src,0,0);if(p>=1){g.drawImage(tmp,0,0);return}
  mg.globalCompositeOperation='destination-in';let gr;
  if(axis==='x'){const e=-soft+(W+2*soft)*p;gr=mg.createLinearGradient(e-soft,0,e,0);gr.addColorStop(0,'#000');gr.addColorStop(1,'rgba(0,0,0,0)');}
  else{const e=H+soft-(H-T.ty+80+2*soft)*p;gr=mg.createLinearGradient(0,e,0,e+soft);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'#000');}
  mg.fillStyle=gr;mg.fillRect(0,0,W,H);g.drawImage(tmp,0,0);}
window.setT=function(t){
  $('#ph').style.transform=`scale(${1.08-.08*io(seg(t,0,TOTAL))})`;
  $('#dusk').style.opacity=.75*io(seg(t,4.2,6.4));
  g.clearRect(0,0,W,H);
  const pg=io(seg(t,.5,2.6)); if(pg>0){reveal(gar,gsh,pg,'x',160);g.globalAlpha=out(seg(t,1.6,2.8));g.drawImage(bws,0,0);g.globalAlpha=1;}
  const pt=io(seg(t,1.9,4.9));
  if(pt>0){g.save();const sc=.94+.06*out(pt);g.translate(T.cx,H);g.scale(sc,sc);g.translate(-T.cx,-H);g.globalAlpha=cl(pt*2.5);reveal(tree,tsh,pt,'y',260);g.restore();}
  // luminițele: de jos în sus pe brad, de la stânga la dreapta pe ghirlandă
  const tw=(ph,sp)=>.78+.22*Math.sin(t*sp+ph);
  for(const [x,y,a,ph] of TL){const on=out(seg(t,5.0+1.6*(1-(y-T.ty)/(H-T.ty)),5.3+1.6*(1-(y-T.ty)/(H-T.ty))));
    if(pt>.98){if(on<1)dark(g,x,y,(1.2+.9*a)*T.k*.8);bulb(g,x,y,(1.2+.9*a)*T.k,a*on*tw(ph,2.6));}}
  for(const [x,y,a,ph] of GL){const on=out(seg(t,4.9+1.4*x/W,5.2+1.4*x/W));if(pg>.98){if(on<1)dark(g,x,y,2*gk*.8);bulb(g,x,y,2.1*gk,.9*on*tw(ph,2.2));}}
  const st=out(seg(t,6.6,7.3));if(st>0){bulb(g,T.cx,T.ty+2*T.k,26*st,.35*st);bulb(g,T.cx,T.ty+2*T.k,5*T.k,st*(.9+.1*Math.sin(t*3)));}
  // mesajul pe panoul ivoriu: sigla și anul de la început, urarea după ce se aprind luminițele
  up($('#lg'),t,.3,1,14,6); up($('.k'),t,1.0,1,14,6); up($('.h'),t,7.2,1.2,30,12); up($('.s'),t,8.6,.9,14,6); up($('#url'),t,9.4,.9,14,6);
};
setT(0);
</script></body></html>"""

html = (HTML.replace("__TOTAL__", str(TOTAL)).replace("__PH__", str(PH))
        .replace("__CX__", f"{CX:.0f}").replace("__TY__", f"{TY:.0f}").replace("__GY__", f"{GY:.0f}"))
(ROOT / "reel" / "sarbatori.html").write_text(html, encoding="utf-8")
print("OK", TOTAL, "s", round(CX), round(TY), round(GY))
