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
# Stil NMC, complet diferit de Deco&Flair: lumină de zi, ivoriu, verde pădure, Inter subțire; fotografie reală de ambient
# (living ivoriu cu chenare, biblioteca Codex 01). Mesajul stă ÎN chenarul de pe perete, ca o ramă din profile.
NMC_FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">'
NMC_CSS = """
body{background:#EFE7DB;color:#123A2A;font-family:Inter,sans-serif}
.bg{position:absolute;inset:0;background-repeat:no-repeat}
.tx{position:absolute;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center}
.k{font-weight:500;letter-spacing:.42em;text-transform:uppercase;color:#4E7A62}
.h{font-weight:300;line-height:1;letter-spacing:-.03em;color:#123A2A}
.h b{font-weight:500;color:#1C5A40}
.rule{height:1px;background:#1C5A40;opacity:.45}
.s{font-weight:400;color:#2C4A3B;line-height:1.5}
.lnk{font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#123A2A;border-bottom:1.5px solid #123A2A}
.logo{filter:brightness(0) saturate(100%) invert(17%) sepia(26%) saturate(1100%) hue-rotate(108deg) brightness(92%)}
"""
LIV = REPO / "decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png"


def liv_crop(box, w, h, name):
    im = Image.open(LIV).convert("RGB").crop(box)
    im.resize((w * 2, h * 2), Image.LANCZOS).save(CROP / f"{name}.jpg", quality=90)
    s = w / (box[2] - box[0])
    return lambda x, y: ((x - box[0]) * s, (y - box[1]) * s)


def nmc_text(x0, y0, x1, y1, k, hs, ss, ls, wd, extra=""):
    return f"""<div class="tx" style="left:{x0:.0f}px;top:{y0:.0f}px;width:{x1-x0:.0f}px;height:{y1-y0:.0f}px">
 <img class="logo" src="../../nmc-video-interior/assets/nmc-logo-alb.png" style="height:{k*2.1:.0f}px">
 <div class="k" style="font-size:{k:.0f}px;margin-top:{k*3.2:.0f}px">Crăciun 2026</div>
 <div class="h" style="font-size:{hs:.0f}px;margin-top:{k*1.6:.0f}px">Sărbători<br><b>liniștite.</b></div>
 <div class="rule" style="width:{wd*.18:.0f}px;margin-top:{k*2:.0f}px"></div>
 <div class="s" style="font-size:{ss:.0f}px;margin-top:{k*1.6:.0f}px;max-width:{wd*.96:.0f}px">Mulțumim pentru încrederea din 2026.<br>Lumină, liniște și oameni dragi aproape.</div>
 <div class="lnk" style="font-size:{ls:.0f}px;margin-top:{k*2.4:.0f}px;padding-bottom:6px">Profile de interior →</div>{extra}
</div>"""


# desktop: cornișa, fereastra, chenarul mare și lampa; textul în chenar
w, h = 1920, 970
box = (0, 110, 1122, 110 + round(1122 * h / w)); P = liv_crop(box, w, h, "nmc-desktop")
(x0, y0), (x1, y1) = P(540, 180), P(895, 712)
JOBS.append((f"nmc-sarbatori-desktop-{w}x{h}", w, h, NMC_CSS, NMC_FONT + f"""
<div class="bg" style="background:url(img/nmc-desktop.jpg) 0 0/100% 100%"></div>
{nmc_text(x0, y0, x1, min(y1, h - 40), 15, 104, 20, 15, x1 - x0)}""", ""))

# mobil: chenarul mare + canapeaua; textul în chenar
w, h = 1080, 1350
box = (300, 70, 1122, 70 + round(822 * h / w)); P = liv_crop(box, w, h, "nmc-mobil")
(x0, y0), (x1, y1) = P(540, 180), P(895, 712)
JOBS.append((f"nmc-sarbatori-mobil-{w}x{h}", w, h, NMC_CSS, NMC_FONT + f"""
<div class="bg" style="background:url(img/nmc-mobil.jpg) 0 0/100% 100%"></div>
{nmc_text(x0 - 20, y0, x1 + 20, y1, 15, 96, 21, 15, x1 - x0 + 40)}""", ""))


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

for name, w, h, css, body, js in JOBS:
    (OUT / f"{name}.html").write_text(page(w, h, css, body, js), encoding="utf-8")
print("OK", len(JOBS))
