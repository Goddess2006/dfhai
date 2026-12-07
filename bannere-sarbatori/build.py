"""Bannere de sărbători pentru nmcromania.ro și decoflair.ro (desktop + mobil), pereche cu reel-urile de Crăciun.
  NMC „Sărbători liniștite”: lumină de zi, ivoriu + verde pădure, Inter subțire; fotografie reală (living ivoriu cu chenare);
  mesajul e așezat în chenarul de pe perete, ca o ramă din profile. Complet diferit de Deco&Flair.
  Deco&Flair „Sărbători de poveste”: sufragerie cu rozetă, brad din particule de aur, auriu pe cărbune, sigla originală.
Dimensiuni ca la bannerele de 1 Decembrie: NMC 1920x970 / 1080x1350, Deco&Flair 1480x800 / 900x1200.
Imagini: biblioteca Codex `decoflair-inspiratie-50` (07 living, 04 dining). Bradul e desenat pe canvas, peste fotografie.
Rulare: python3 build.py && node render.cjs  → out/*.jpg (+ @2x)
"""
from pathlib import Path
from PIL import Image
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)
CROP = ROOT / "out" / "img"; CROP.mkdir(exist_ok=True)
REPO = ROOT.parent
SRC = {"nmc": REPO / "decoflair-inspiratie-50/imagini/interior/07-living-scafa-led.png",
       "df": REPO / "decoflair-inspiratie-50/imagini/interior/04-dining-rozeta.png"}
# bradul în coordonatele imaginii sursă (1122x1402)
TREE = {"nmc": dict(cx=285, by=913, ty=365, r=150), "df": dict(cx=787, by=913, ty=343, r=175)}

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">'

TREE_JS = r"""
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
function dot(g,x,y,rad,al,warm){const gr=g.createRadialGradient(x,y,0,x,y,rad);
  gr.addColorStop(0,`rgba(255,250,232,${al})`);gr.addColorStop(.3,warm?`rgba(246,205,128,${al*.75})`:`rgba(232,200,150,${al*.6})`);gr.addColorStop(1,'rgba(220,170,90,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,rad,0,Math.PI*2);g.fill();}
function halo(g,T,a){g.save();g.filter=`blur(${T.r*.2}px)`;const gr=g.createLinearGradient(0,T.ty,0,T.by);
  gr.addColorStop(0,`rgba(255,205,120,${.12*a})`);gr.addColorStop(1,`rgba(240,170,80,${.26*a})`);g.fillStyle=gr;
  g.beginPath();g.moveTo(T.cx,T.ty);g.lineTo(T.cx+T.r,T.by);g.lineTo(T.cx-T.r,T.by);g.closePath();g.fill();g.restore();}
function star(g,x,y,s,rays){dot(g,x,y,s*3.2,.3,true);dot(g,x,y,s*.9,.95,true);g.strokeStyle='rgba(255,244,215,.9)';
  for(let j=0;j<rays;j++){const a=j*Math.PI*2/rays, L=(rays>4&&j%2)?s*.8:s*1.7; g.lineWidth=(rays>4&&j%2)?1:2; g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*L,y+Math.sin(a)*L);g.stroke();}}
function spiralTree(g,T,k){ // NMC: ghirlandă dublă în spirală
  const N=1400,TURNS=11; const pt=(u,ph)=>{const a=u*TURNS*Math.PI*2+ph, r=(1-u)*T.r*(0.15+0.85*Math.pow(1-u,0.15)); return [T.cx+r*Math.sin(a), T.by-u*(T.by-T.ty)+r*Math.cos(a)*0.16, Math.cos(a)];};
  g.globalCompositeOperation='lighter'; halo(g,T,.7);
  for(const ph of [0,Math.PI]) for(const front of [false,true]){g.lineWidth=(front?2.2:1.2)*k;g.shadowColor='rgba(245,200,120,.9)';g.shadowBlur=front?14*k:6*k;
    g.beginPath();let on=false;for(let i=0;i<=N;i++){const [x,y,z]=pt(i/N,ph);const f=z>-.05;if(f===front){if(!on){g.moveTo(x,y);on=true}else g.lineTo(x,y)}else on=false;}
    g.strokeStyle=front?`rgba(250,222,165,${ph?.45:.75})`:'rgba(220,180,120,.22)';g.stroke();}
  g.shadowBlur=0;
  for(let j=0;j<2*N;j+=5){const i=j>>1,ph=(j&1)?Math.PI:0;const [x,y,z]=pt(i/N,ph);const tw=.55+.45*Math.sin(3.1*(2+rnd(j)*3)+rnd(j+9)*6);const fr=z>0;
    dot(g,x,y,(fr?13:8)*k,(fr?.9:.32)*tw,false);}
  star(g,T.cx,T.ty-26*k,26*k,4); g.globalCompositeOperation='source-over';}
function goldTree(g,T,k){ // Deco&Flair: particule de aur
  const N=2300; g.globalCompositeOperation='lighter'; halo(g,T,1);
  for(let i=0;i<N;i++){const u=1-Math.sqrt(rnd(i*3+1)),a=rnd(i*3+2)*Math.PI*2,sh=.82+.18*rnd(i*3+3),r=(1-u)*T.r*sh,z=Math.cos(a);
    const x=T.cx+r*Math.sin(a), y=T.by-u*(T.by-T.ty)+r*z*.14, big=rnd(i+17)>.93, fr=z>0, tw=.55+.45*Math.sin(5.3*(2.2+rnd(i+19)*3)+rnd(i+7)*30);
    dot(g,x,y,(big?(fr?20:12):(fr?9:6))*k,(fr?1:.45)*tw*(.6+.4*(.35+.65*rnd(i+13))),rnd(i+19)>.4);}
  for(let i=0;i<70;i++) dot(g,rnd(i+1)*g.canvas.width,rnd(i+2)*g.canvas.height,(2.5+rnd(i+3)*4)*k,.3*rnd(i+5),true);
  star(g,T.cx,T.ty-34*k,40*k,8);
  const gr=g.createLinearGradient(T.cx-T.r*2.2,0,T.cx+T.r*2.2,0);gr.addColorStop(0,'rgba(255,220,160,0)');gr.addColorStop(.5,'rgba(255,236,200,.4)');gr.addColorStop(1,'rgba(255,220,160,0)');
  g.fillStyle=gr;g.fillRect(T.cx-T.r*2.2,T.ty-34*k-2*k,T.r*4.4,4*k); g.globalCompositeOperation='source-over';}
"""


def crop(key, w, h, name, flip=False):
    """Decupează sursa la proporția containerului, cu bradul înăuntru; întoarce coordonatele bradului în container."""
    im = Image.open(SRC[key]).convert("RGB"); W, H = im.size; T = dict(TREE[key])
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); T["cx"] = W - T["cx"]
    if w / h >= W / H:
        cw, ch = W, round(W * h / w)
        y0 = min(max(0, T["by"] + 60 - ch), H - ch); y0 = max(0, min(y0, T["ty"] - 90)) if T["ty"] - 90 < y0 else y0
        box = (0, y0, W, y0 + ch)
    else:
        cw, ch = round(H * w / h), H
        x0 = min(max(0, T["cx"] - cw // 2), W - cw); box = (x0, 0, x0 + cw, H)
    c = im.crop(box); s = w / c.size[0]
    c.resize((w * 2, h * 2), Image.LANCZOS).save(CROP / f"{name}.jpg", quality=90)
    return {"cx": (T["cx"] - box[0]) * s, "by": (T["by"] - box[1]) * s, "ty": (T["ty"] - box[1]) * s, "r": T["r"] * s, "k": s / 1.369}


def page(w, h, css, body, js):
    return f"""<!doctype html><html lang="ro"><head><meta charset="utf-8">{FONTS}<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;overflow:hidden;position:relative;font-family:Inter,sans-serif}}
.ph{{position:absolute;overflow:hidden}} .ph img{{position:absolute;inset:0;width:100%;height:100%}} .ph canvas{{position:absolute;inset:0;width:100%;height:100%}}
{css}</style></head><body>{body}<script>{TREE_JS}{js}</script></body></html>"""


def canvas_js(T, fn, w, h, filt):
    return (f"(()=>{{const c=document.getElementById('cv');c.width={w}*2;c.height={h}*2;const g=c.getContext('2d');g.scale(2,2);"
            f"document.querySelector('.ph img').style.filter='{filt}';"
            f"{fn}(g,{json.dumps({k: round(v, 1) for k, v in T.items() if k != 'k'})},{T['k']:.3f});}})();")


JOBS = []

# ------------------------------------------------------------------ NMC
# Stil NMC, complet diferit de Deco&Flair: lumină de zi, ivoriu + verde pădure, Inter; fotografie reală de ambient
# (living ivoriu cu chenare, biblioteca Codex 01), îmbrăcată de sărbători: brad natural (desenat ac cu ac pe canvas),
# luminițe calde, globuri mate ivoriu/salvie/verde, ghirlandă de brad pe cornișă, coroniță în chenarul din stânga.
NMC_FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">'
NMC_CSS = """
body{background:#EFE7DB;color:#123A2A;font-family:Inter,sans-serif}
.bg{position:absolute;background-repeat:no-repeat}
#cv{position:absolute;left:0;top:0}
.tx{position:absolute;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center}
.k{font-weight:500;letter-spacing:.42em;text-transform:uppercase;color:#3F6E55}
.h{font-weight:300;line-height:1;letter-spacing:-.03em;color:#123A2A}
.h b{font-weight:500;color:#1C5A40}
.rule{height:1px;background:#1C5A40;opacity:.45}
.s{font-weight:400;color:#2C4A3B;line-height:1.5}
.lnk{font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#F4EEE4;background:#1C5A40;border-radius:999px}
.logo{filter:brightness(0) saturate(100%) invert(17%) sepia(26%) saturate(1100%) hue-rotate(108deg) brightness(92%)}
"""
LIV = REPO / "decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png"

NMC_JS = r"""
let SEED=1; function q(){SEED++;const x=Math.sin(SEED*91.7+17.3)*43758.5453;return x-Math.floor(x)}
const hsl=(h,s,l,a=1)=>`hsla(${h},${s}%,${l}%,${a})`;
function sprig(g,x0,y0,ang,len,nl,light,k,droop){ // o ramură de brad: tulpină + ace pe ambele părți
  const n=Math.max(4,Math.round(len/(2.4*k))), P=[];
  for(let i=0;i<=n;i++){const t=i/n;P.push([x0+Math.cos(ang)*len*t, y0+Math.sin(ang)*len*t+droop*len*t*t]);}
  g.lineCap='round'; g.strokeStyle=hsl(28,22,Math.max(7,light*.55)); g.lineWidth=1.2*k;
  g.beginPath(); g.moveTo(P[0][0],P[0][1]); for(const p of P) g.lineTo(p[0],p[1]); g.stroke();
  for(let i=1;i<=n;i++){const t=i/n,[x,y]=P[i],[px,py]=P[i-1],da=Math.atan2(y-py,x-px);
    const L=nl*(.5+.5*Math.sin(Math.PI*Math.min(1,t*.9+.12)))*(.8+.4*q());
    for(const s of [-1,1]){const a=da+s*(.7+.4*q()); g.strokeStyle=hsl(138+q()*18,18+q()*14,Math.max(4,light+(q()-.5)*9+t*6));
      g.lineWidth=(.85+q()*.55)*k; g.beginPath(); g.moveTo(x,y); g.lineTo(x+Math.cos(a)*L,y+Math.sin(a)*L); g.stroke();}
    if(q()<.55){const a=da+(q()-.5)*1.4; g.strokeStyle=hsl(110+q()*30,16+q()*10,Math.min(44,light+9+q()*7)); g.lineWidth=.8*k;
      g.beginPath(); g.moveTo(x,y); g.lineTo(x+Math.cos(a)*L*.75,y+Math.sin(a)*L*.75-L*.15); g.stroke();}}
  return P;}
function bulb(g,x,y,s,a){g.save();g.globalCompositeOperation='lighter';
  let gr=g.createRadialGradient(x,y,0,x,y,s*5);gr.addColorStop(0,`rgba(255,210,140,${.13*a})`);gr.addColorStop(1,'rgba(255,190,110,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,s*5,0,7);g.fill();
  gr=g.createRadialGradient(x,y,0,x,y,s*1.7);gr.addColorStop(0,`rgba(255,253,244,${a})`);gr.addColorStop(.45,`rgba(255,226,165,${.85*a})`);gr.addColorStop(1,'rgba(255,200,120,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,s*1.7,0,7);g.fill();g.restore();}
const BALLS=[['#fffdf7','#eae1cf','#a89a82'],['#dfe9d8','#9fb89c','#4e6a52'],['#6c967a','#2f5a42','#11301f'],['#fbf6ec','#e6dccb','#b3a58d'],['#f2efe6','#cfd8c6','#7d917c']];
function ball(g,x,y,r,c,k){g.strokeStyle='rgba(70,60,45,.55)';g.lineWidth=.9*k;g.beginPath();g.moveTo(x,y-r*2.4);g.lineTo(x,y-r);g.stroke();
  g.fillStyle='#c9bda6';g.fillRect(x-r*.22,y-r*1.14,r*.44,r*.3);
  g.save();g.shadowColor='rgba(10,30,20,.45)';g.shadowBlur=r*.8;g.shadowOffsetY=r*.25;
  const gr=g.createRadialGradient(x-r*.4,y-r*.42,r*.05,x,y,r*1.05);gr.addColorStop(0,c[0]);gr.addColorStop(.55,c[1]);gr.addColorStop(1,c[2]);
  g.fillStyle=gr;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore();
  g.fillStyle='rgba(255,238,205,.6)';g.beginPath();g.ellipse(x-r*.36,y-r*.4,r*.17,r*.1,-.6,0,7);g.fill();}
function bow(g,x,y,s,k){ // fundă de catifea ivorie
  const C=(a,b)=>{const gr=g.createLinearGradient(x-s*1.4,y-s,x+s*1.4,y+s);gr.addColorStop(0,a);gr.addColorStop(1,b);return gr};
  g.save();g.shadowColor='rgba(20,30,20,.35)';g.shadowBlur=s*.5;g.shadowOffsetY=s*.15;
  g.fillStyle=C('#f7f1e6','#cbbda6');
  for(const d of [-1,1]){g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+d*s*.6,y+s*.9,x+d*s*1.2,y+s*2.6,x+d*s*.9,y+s*3.2);
    g.lineTo(x+d*s*.55,y+s*2.85);g.lineTo(x+d*s*.4,y+s*3.3);g.bezierCurveTo(x+d*s*.5,y+s*2.2,x+d*s*.2,y+s*.9,x,y);g.fill();}
  g.fillStyle=C('#fbf7ef','#c2b39a');
  for(const d of [-1,1]){g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+d*s*.5,y-s*1.0,x+d*s*1.6,y-s*1.1,x+d*s*1.5,y-s*.15);
    g.bezierCurveTo(x+d*s*1.45,y+s*.55,x+d*s*.6,y+s*.4,x,y);g.fill();}
  g.restore();g.fillStyle='#e9dfcd';g.beginPath();g.ellipse(x,y,s*.32,s*.38,0,0,7);g.fill();
  g.strokeStyle='rgba(150,130,100,.35)';g.lineWidth=k;for(const d of [-1,1]){g.beginPath();g.moveTo(x+d*s*.4,y-s*.05);g.quadraticCurveTo(x+d*s*.9,y-s*.55,x+d*s*1.3,y-s*.2);g.stroke();}}
function firTree(g,W,H,T,k){ // brad natural: etaje de ramuri în jurul trunchiului, sortate în adâncime
  SEED=T.seed||7; const L0=document.createElement('canvas');L0.width=g.canvas.width;L0.height=g.canvas.height;
  const t=L0.getContext('2d');t.setTransform(g.getTransform());
  const Ht=T.by-T.ty, tiers=Math.round(Ht/(11*k)), B=[];
  for(let i=0;i<tiers;i++){const u=i/tiers,y=T.by-u*Ht; if(y>H+T.r*.3) continue;
    const rad=T.r*(Math.pow(1-u,1.05)*.94+.02), nb=Math.round(7+14*(1-u));
    for(let j=0;j<nb;j++){const a=j/nb*Math.PI*2+q()*.8+i*2.4; B.push({a,z:Math.cos(a),y:y+(q()-.5)*9*k,L:rad*(.78+.32*q()),u});}}
  B.sort((p,o)=>p.z-o.z); const lights=[], orn=[];
  // umbră interioară: masa întunecată a bradului
  t.fillStyle='rgba(8,26,16,.92)';t.beginPath();t.moveTo(T.cx,T.ty+8*k);
  for(let i=0;i<=40;i++){const u=i/40,y=T.ty+u*Ht,r=T.r*(Math.pow(u,1.05)*.8+.03)*(.92+.1*Math.sin(i*2.7));t.lineTo(T.cx+r,y);}
  for(let i=40;i>=0;i--){const u=i/40,y=T.ty+u*Ht,r=T.r*(Math.pow(u,1.05)*.8+.03)*(.92+.1*Math.cos(i*3.1));t.lineTo(T.cx-r,y);} t.fill();
  for(const b of B){const sx=Math.sin(b.a),ex=sx*b.L,ey=b.z*b.L*.22+b.L*.18,len=Math.hypot(ex,ey),ang=Math.atan2(ey,ex);
    const light=6+15*Math.pow((b.z+1)/2,1.4)-sx*5+b.u*3, nl=(10-3.5*b.u)*k;
    const P=sprig(t,T.cx+sx*3*k,b.y,ang,len,nl,light,k,.12);
    const tip=P[P.length-1];
    // smocuri la vârf (volum pentru ramurile din față)
    const nt=b.z>.2?4:2; for(let m=0;m<nt;m++){const aa=(sx>=0?0:Math.PI)+(q()-.5)*2.6+(b.z>.2?(q()-.5)*2:0);
      sprig(t,tip[0]-(ex/len||0)*len*.25,tip[1]-(ey/len||0)*len*.25,aa*.5+ang*.5+(q()-.5)*1.4,T.r*(.16+.1*q())*(1-.85*b.u),nl*.85,light+3,k,.25);}
    // ramuri laterale
    for(const f of [.45,.7]){const p=P[Math.floor(f*(P.length-1))];for(const s of [-1,1]) sprig(t,p[0],p[1],ang+s*(.55+.3*q()),len*.3*(.8+.4*q())+6*k,nl*.8,light+1,k,.2);}
    if(q()<(b.z>0?.5:b.z>-.5?.22:0)){const p=P[Math.floor((.6+.4*q())*(P.length-1))];lights.push([p[0]+(q()-.5)*8*k,p[1]+(q()-.5)*8*k,(.3+.7*(b.z+1)/2)]);}
    if(b.z>-.1&&q()<.2){orn.push(1);ball(t,tip[0]-(ex/len||0)*len*.12,tip[1]+T.r*.035,T.r*(.05+.02*q()),BALLS[Math.floor(q()*BALLS.length)],k);}}
  // lumina ferestrei din stânga + umbră pe dreapta, doar pe brad
  t.globalCompositeOperation='source-atop';const sh=t.createLinearGradient(T.cx-T.r,0,T.cx+T.r,0);
  sh.addColorStop(0,'rgba(255,236,200,.10)');sh.addColorStop(.5,'rgba(0,0,0,0)');sh.addColorStop(1,'rgba(5,18,10,.35)');t.fillStyle=sh;t.fillRect(0,0,W,H);
  t.globalCompositeOperation='source-over';
  // umbra bradului pe perete
  g.save();g.filter=`blur(${T.r*.12}px)`;g.globalAlpha=.28;g.translate(T.r*.16,T.r*.05);g.drawImage(L0,0,0,W,H);g.restore();
  g.drawImage(L0,0,0,W,H);
  // halou cald + luminițe
  g.save();g.globalCompositeOperation='lighter';g.filter=`blur(${T.r*.25}px)`;const hg=g.createLinearGradient(0,T.ty,0,T.by);
  hg.addColorStop(0,'rgba(255,200,120,.03)');hg.addColorStop(1,'rgba(255,180,100,.07)');g.fillStyle=hg;
  g.beginPath();g.moveTo(T.cx,T.ty);g.lineTo(T.cx+T.r*1.05,T.by);g.lineTo(T.cx-T.r*1.05,T.by);g.fill();g.restore();
  for(const [x,y,a] of lights) bulb(g,x,y,(1.2+.9*a)*k,a*(.75+.25*q()));
  bulb(g,T.cx,T.ty+2*k,4*k,1);}
function layer(g,W,H,k,fn){const c=document.createElement('canvas');c.width=g.canvas.width;c.height=g.canvas.height;const t=c.getContext('2d');t.setTransform(g.getTransform());fn(t);
  g.save();g.shadowColor='rgba(40,30,15,.38)';g.shadowBlur=12*k;g.shadowOffsetX=5*k;g.shadowOffsetY=10*k;g.drawImage(c,0,0,W,H);g.restore();}
function garland(g,x0,x1,y0,sw,sag,k,seed){ // ghirlandă de brad cu luminițe, în feston, prinsă cu funde
  SEED=seed||3; const n=Math.round((x1-x0)/sw), pts=[], bl=[];
  const Y=x=>{const f=((x-x0)/sw)%1;return y0+sag*Math.sin(Math.PI*f)};
  for(let x=x0;x<=x1;x+=2.6*k){const y=Y(x);pts.push([x,y]);}
  for(const [x,y] of pts){if(q()<.55) continue; const a=(q()<.5?0:Math.PI)+(q()-.5)*1.6+.5;
    sprig(g,x,y,a,(18+14*q())*k,7.5*k,12+14*q(),k*.8,.35);}
  for(let x=x0+6*k;x<x1;x+=19*k){const y=Y(x)+(q()-.3)*9*k;bl.push([x,y]);}
  for(const [x,y] of bl) bulb(g,x,y,2.1*k,.85);
  for(let i=0;i<=n;i++) bow(g,x0+i*sw,y0+2*k,11*k,k);}
function wreath(g,x,y,r,k,top){ // coroniță cu panglică
  SEED=11; g.strokeStyle='#e7dccb';g.lineWidth=5*k;g.beginPath();g.moveTo(x,top);g.lineTo(x,y-r);g.stroke();
  g.strokeStyle='rgba(120,100,70,.25)';g.lineWidth=1.2*k;g.beginPath();g.moveTo(x+2*k,top);g.lineTo(x+2*k,y-r);g.stroke();
  g.strokeStyle='#14301f';g.lineWidth=r*.36;g.beginPath();g.arc(x,y,r,0,7);g.stroke();
  for(let i=0;i<420;i++){const a=q()*Math.PI*2,rr=r*(.78+.44*q()),px=x+Math.cos(a)*rr,py=y+Math.sin(a)*rr;
    const ang=a+Math.PI/2*(q()<.5?1:-1)+(q()-.5)*.9; sprig(g,px,py,ang,(14+12*q())*k,6.5*k,10+18*q()-Math.sin(a)*4,k*.8,.1);}
  for(let i=0;i<26;i++){const a=i/26*Math.PI*2+q()*.2,rr=r*(.85+.3*q());bulb(g,x+Math.cos(a)*rr,y+Math.sin(a)*rr,2*k,.85);}
  for(let i=0;i<7;i++){const a=i/7*Math.PI*2+.4;ball(g,x+Math.cos(a)*r*1.02,y+Math.sin(a)*r*1.02,r*.1,BALLS[i%BALLS.length],k);}
  bow(g,x,y-r*.98,r*.2,k);}
"""


def liv_crop(box, w, h, name, filt=None):
    from PIL import ImageEnhance
    im = Image.open(LIV).convert("RGB").crop(box)
    im = ImageEnhance.Brightness(im).enhance(.95)
    im.resize((w * 2, h * 2), Image.LANCZOS).save(CROP / f"{name}.jpg", quality=90)
    s = w / (box[2] - box[0])
    return (lambda x, y: ((x - box[0]) * s, (y - box[1]) * s)), s


def nmc_text(x0, y0, x1, y1, k, hs, ss, ls, wd, extra="", lnk="Profile de interior →"):
    return f"""<div class="tx" style="left:{x0:.0f}px;top:{y0:.0f}px;width:{x1-x0:.0f}px;height:{y1-y0:.0f}px">
 <img class="logo" src="../../nmc-video-interior/assets/nmc-logo-alb.png" style="height:{k*2.1:.0f}px">
 <div class="k" style="font-size:{k:.0f}px;margin-top:{k*2.6:.0f}px">Crăciun 2026</div>
 <div class="h" style="font-size:{hs:.0f}px;margin-top:{k*1.4:.0f}px">Sărbători<br><b>liniștite.</b></div>
 <div class="rule" style="width:{wd*.18:.0f}px;margin-top:{k*1.8:.0f}px"></div>
 <div class="s" style="font-size:{ss:.0f}px;margin-top:{k*1.5:.0f}px;max-width:{wd*.85:.0f}px">Vă mulțumim pentru încrederea din 2026.<br>Vă dorim lumină, liniște și oameni dragi aproape.</div>
 <div class="lnk" style="font-size:{ls:.0f}px;margin-top:{k*2.2:.0f}px;padding:{ls*1.15:.0f}px {ls*2.2:.0f}px">{lnk}</div>{extra}
</div>"""


def nmc_js(w, h, calls):
    return (f"(()=>{{const c=document.getElementById('cv');c.width={w}*2;c.height={h}*2;c.style.width='{w}px';c.style.height='{h}px';"
            f"const g=c.getContext('2d');g.scale(2,2);{NMC_JS}{calls}}})();")


# desktop: coroniță în chenarul stâng, mesaj în chenarul mare, brad în dreapta (în fața lămpii), ghirlandă pe cornișă
w, h = 1920, 970
box = (0, 70, 1122, 70 + round(1122 * h / w)); P, s = liv_crop(box, w, h, "nmc-desktop")
(x0, y0), (x1, y1) = P(540, 180), P(895, 712)
cx, ty = P(1062, 200); gx0, gy = P(300, 148); gx1, _ = P(1122, 148); wx, wy = P(392, 345)
calls = (f"layer(g,{w},{h},1.5,t=>{{wreath(t,{wx:.0f},{wy:.0f},108,1.5,{gy+10:.0f});garland(t,{gx0:.0f},{gx1+60:.0f},{gy:.0f},{(gx1-gx0)/4.5:.0f},44,1.5,3);}});"
         f"firTree(g,{w},{h},{{cx:{cx+20:.0f},ty:{ty:.0f},by:{ty+1000:.0f},r:470,seed:7}},2.1);")
JOBS.append((f"nmc-sarbatori-desktop-{w}x{h}", w, h, NMC_CSS, NMC_FONT + f"""
<div class="bg" style="left:0;top:0;width:{w}px;height:{h}px;background:url(img/nmc-desktop.jpg) 0 0/100% 100%"></div>
<canvas id="cv"></canvas>
{nmc_text(x0, y0 + 40, x1, min(y1, h - 30), 15, 104, 20, 14, x1 - x0)}""", nmc_js(w, h, calls)))

# mobil: sus fotografia (brad în fața chenarului mare, coroniță, ghirlandă), jos mesajul pe ivoriu
w, h = 1080, 1350; ph = 850
box = (262, 60, 1122, 60 + round(860 * ph / w)); P, s = liv_crop(box, w, ph, "nmc-mobil")
cx, ty = P(716, 215); gx0, gy = P(262, 148); gx1, _ = P(1122, 148); wx, wy = P(392, 360)
calls = (f"layer(g,{w},{ph},1.2,t=>{{wreath(t,{wx:.0f},{wy:.0f},82,1.15,{gy+8:.0f});garland(t,{gx0-40:.0f},{gx1+40:.0f},{gy:.0f},{(gx1-gx0)/3.5:.0f},34,1.2,5);}});"
         f"firTree(g,{w},{ph},{{cx:{cx:.0f},ty:{ty:.0f},by:{ty+820:.0f},r:390,seed:9}},1.8);")
JOBS.append((f"nmc-sarbatori-mobil-{w}x{h}", w, h, NMC_CSS + ".pan{position:absolute;left:0;right:0;background:#EFE7DB}", NMC_FONT + f"""
<div class="bg" style="left:0;top:0;width:{w}px;height:{ph}px;background:url(img/nmc-mobil.jpg) 0 0/100% 100%"></div>
<canvas id="cv"></canvas>
<div class="pan" style="top:{ph}px;height:{h-ph}px;box-shadow:0 -18px 40px rgba(18,58,42,.18)"></div>
{nmc_text(60, ph + 10, w - 60, h - 10, 13, 80, 20, 14, w - 120)}""", nmc_js(w, ph, calls)))


# ---- postări Facebook / Instagram (aceeași scenă; în loc de buton de site: nmcromania.ro)
PAN = ".pan{position:absolute;left:0;right:0;background:#EFE7DB}"
# feed 4:5 (Instagram + Facebook)
JOBS.append(("nmc-post-feed-1080x1350", w, h, NMC_CSS + PAN, NMC_FONT + f"""
<div class="bg" style="left:0;top:0;width:{w}px;height:{ph}px;background:url(img/nmc-mobil.jpg) 0 0/100% 100%"></div>
<canvas id="cv"></canvas>
<div class="pan" style="top:{ph}px;height:{h-ph}px;box-shadow:0 -18px 40px rgba(18,58,42,.18)"></div>
{nmc_text(60, ph + 10, w - 60, h - 10, 13, 80, 20, 15, w - 120, lnk="nmcromania.ro")}""", nmc_js(w, ph, calls)))
# pătrat 1:1 (grilă Instagram, Facebook)
w, h = 1080, 1080; ph = 700
box = (262, 60, 1122, 60 + round(860 * ph / w)); P, s = liv_crop(box, w, ph, "nmc-patrat")
cx, ty = P(716, 215); gx0, gy = P(262, 148); gx1, _ = P(1122, 148); wx, wy = P(392, 360)
calls = (f"layer(g,{w},{ph},1.2,t=>{{wreath(t,{wx:.0f},{wy:.0f},82,1.15,{gy+8:.0f});garland(t,{gx0-40:.0f},{gx1+40:.0f},{gy:.0f},{(gx1-gx0)/3.5:.0f},34,1.2,5);}});"
         f"firTree(g,{w},{ph},{{cx:{cx:.0f},ty:{ty:.0f},by:{ty+820:.0f},r:390,seed:9}},1.8);")
JOBS.append((f"nmc-post-patrat-{w}x{h}", w, h, NMC_CSS + PAN, NMC_FONT + f"""
<div class="bg" style="left:0;top:0;width:{w}px;height:{ph}px;background:url(img/nmc-patrat.jpg) 0 0/100% 100%"></div>
<canvas id="cv"></canvas>
<div class="pan" style="top:{ph}px;height:{h-ph}px;box-shadow:0 -18px 40px rgba(18,58,42,.18)"></div>
<div class="tx" style="left:60px;top:{ph}px;width:{w-120}px;height:{h-ph}px">
 <div class="k" style="font-size:14px">nmc · Crăciun 2026</div>
 <div class="h" style="font-size:84px;margin-top:22px">Sărbători <b>liniștite.</b></div>
 <div class="s" style="font-size:22px;margin-top:20px">Lumină, liniște și oameni dragi aproape.</div>
 <div class="lnk" style="font-size:15px;margin-top:28px;padding:17px 34px">nmcromania.ro</div>
</div>""", nmc_js(w, ph, calls)))


# ------------------------------------------------------------------ Deco&Flair
DF_CSS = """
body{background:#0c0a08;color:#F6F0E4}
.frame{position:absolute;border:1px solid rgba(194,161,94,.45)}
.k{font-size:var(--k);letter-spacing:.32em;color:#E2CB94;font-weight:500}
.h{font-family:'Cormorant Garamond',serif;font-weight:500;line-height:.94;color:#fff}
.h em{font-style:italic;font-weight:400;background:linear-gradient(100deg,#B08A45 0%,#F3E2B4 38%,#C9A35A 58%,#FFF1CC 74%,#B8914B 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.s{font-family:'Cormorant Garamond',serif;font-style:italic;color:#EFE6D6}
.line{height:1px;background:linear-gradient(90deg,#C2A15E,transparent)}
.m{color:#C9BDA8;font-weight:300;line-height:1.5}
.btn{display:inline-block;background:linear-gradient(100deg,#B08A45,#E2CB94 50%,#B8914B);color:#141210;border-radius:2px;font-weight:600;letter-spacing:.14em;text-transform:uppercase}
"""
w, h = 1480, 800
T = crop("df", 918, 800, "df-desktop")
JOBS.append((f"decoflair-sarbatori-desktop-{w}x{h}", w, h, DF_CSS + ".k{--k:16px}", f"""
<div class="ph" style="right:0;top:0;width:918px;height:800px"><img src="img/df-desktop.jpg"><canvas id="cv"></canvas></div>
<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0c0a08 38%,rgba(12,10,8,.86) 46%,rgba(12,10,8,.2) 66%,rgba(12,10,8,0) 100%)"></div>
<div class="frame" style="inset:28px"></div>
<div style="position:absolute;left:96px;top:86px;width:640px">
 <img src="../../decoflair-reels-dorinta/assets/logo-wide.png" style="width:240px;display:block">
 <div class="k" style="margin-top:56px">DECO&amp;FLAIR VĂ UREAZĂ</div>
 <div class="h" style="font-size:124px;margin-top:20px">Sărbători<br><em>de poveste.</em></div>
 <div class="s" style="font-size:36px;margin-top:26px">În casa în care se întorc toți.</div>
 <div class="line" style="width:300px;margin-top:28px"></div>
 <div class="m" style="font-size:17px;margin-top:20px;width:470px">Crăciun fericit și un 2027 de poveste! Mulțumim că ați fost alături de noi.</div>
 <div class="btn" style="font-size:15px;padding:17px 34px;margin-top:30px">Descoperă colecția</div>
</div>""", canvas_js(T, "goldTree", 918, 800, "brightness(.6) saturate(1.02) sepia(.18)")))

w, h = 900, 1200
T = crop("df", 900, 740, "df-mobil")
JOBS.append((f"decoflair-sarbatori-mobil-{w}x{h}", w, h, DF_CSS + ".k{--k:17px}", f"""
<div class="ph" style="left:0;top:0;width:900px;height:740px"><img src="img/df-mobil.jpg"><canvas id="cv"></canvas></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,10,8,.92) 0%,rgba(12,10,8,.55) 12%,rgba(12,10,8,0) 24%,rgba(12,10,8,0) 46%,rgba(12,10,8,.88) 60%,#0c0a08 66%)"></div>
<div class="frame" style="inset:22px"></div>
<img src="../../decoflair-reels-dorinta/assets/logo-wide.png" style="position:absolute;left:50%;top:56px;width:210px;margin-left:-105px">
<div style="position:absolute;left:0;right:0;top:730px;text-align:center">
 <div class="k">DECO&amp;FLAIR VĂ UREAZĂ</div>
 <div class="h" style="font-size:112px;margin-top:18px">Sărbători<br><em>de poveste.</em></div>
 <div class="s" style="font-size:34px;margin-top:22px">În casa în care se întorc toți.</div>
 <div class="btn" style="font-size:15px;padding:17px 36px;margin-top:30px">Descoperă colecția</div>
</div>""", canvas_js(T, "goldTree", 900, 740, "brightness(.6) saturate(1.02) sepia(.18)")))

# ---- postări Facebook / Instagram Deco&Flair (auriu pe cărbune, Cormorant; în loc de buton: decoflair.ro)
DF_POST = ".url{font-size:22px;letter-spacing:.32em;color:#E2CB94;font-weight:500}"
def df_post(w, h, ph, hs, name):
    T = crop("df", w, ph, name)
    return T, f"""
<div class="ph" style="left:0;top:0;width:{w}px;height:{ph}px"><img src="img/{name}.jpg"><canvas id="cv"></canvas></div>
<div style="position:absolute;left:0;right:0;top:0;height:{ph+4}px;background:linear-gradient(180deg,rgba(12,10,8,.9) 0%,rgba(12,10,8,.4) 13%,rgba(12,10,8,0) 26%,rgba(12,10,8,0) 64%,rgba(12,10,8,.85) 88%,#0c0a08 100%)"></div>
<div style="position:absolute;left:0;right:0;top:{ph}px;bottom:0;background:#0c0a08"></div>
<div class="frame" style="inset:24px"></div>
<img src="../../decoflair-reels-dorinta/assets/logo-wide.png" style="position:absolute;left:50%;top:60px;width:220px;margin-left:-110px">
<div style="position:absolute;left:0;right:0;top:{ph-30}px;text-align:center">
 <div class="k">DECO&amp;FLAIR VĂ UREAZĂ</div>
 <div class="h" style="font-size:{hs}px;margin-top:16px">Sărbători{'<br>' if hs > 100 else ' '}<em>de poveste.</em></div>
 <div class="s" style="font-size:34px;margin-top:20px">În casa în care se întorc toți.</div>
 <div class="line" style="width:220px;margin:26px auto 0;background:linear-gradient(90deg,transparent,#C2A15E,transparent)"></div>
 <div class="url" style="margin-top:22px">DECOFLAIR.RO</div>
</div>"""
for w, h, ph, hs, name in [(1080, 1350, 860, 122, "df-post-feed"), (1080, 1080, 700, 96, "df-post-patrat")]:
    T, body = df_post(w, h, ph, hs, name)
    JOBS.append((f"decoflair-post-{'feed' if h == 1350 else 'patrat'}-{w}x{h}", w, h, DF_CSS + DF_POST + ".k{--k:17px}", body,
                 canvas_js(T, "goldTree", w, ph, "brightness(.6) saturate(1.02) sepia(.18)")))


for name, w, h, css, body, js in JOBS:
    (OUT / f"{name}.html").write_text(page(w, h, css, body, js), encoding="utf-8")
print("OK", len(JOBS))
