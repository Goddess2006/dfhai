"""Bannere de sărbători pentru nmcromania.ro și decoflair.ro (desktop + mobil), pereche cu reel-urile de Crăciun.
  NMC „Sărbători liniștite”: stil complet diferit de Deco&Flair: luminos, editorial, sans-serif, ivoriu / verde pădure / salvie;
  brad construit din profile NMC (coduri reale), pe panou verde cu grilă tehnică. Fără fotografie, fără auriu.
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
# Stil NMC complet diferit de Deco&Flair: luminos, editorial, sans-serif (Inter), ivoriu + verde pădure + salvie,
# fără auriu, fără fotografie de lux. Bradul e „construit” din profile NMC tăiate la 45°, pe un panou verde cu grilă tehnică.
NMC_FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;800&family=IBM+Plex+Mono:wght@400;500&display=block" rel="stylesheet">'
NMC_CSS = """
body{background:#F2ECE3;color:#123A2A;font-family:Inter,sans-serif}
.mono{font-family:'IBM Plex Mono',monospace;letter-spacing:.12em;text-transform:uppercase}
.k{color:#2E7A57;font-weight:500}
.h{font-weight:800;line-height:.92;letter-spacing:-.045em;color:#123A2A}
.h span{color:#2E7A57}
.s{font-weight:500;color:#123A2A;line-height:1.35}
.m{color:#5B6B62;line-height:1.5}
.btn{display:inline-flex;align-items:center;gap:14px;background:#123A2A;color:#F2ECE3;border-radius:999px;font-weight:600}
.panel{position:absolute;background:#1C5A40;overflow:hidden}
.panel:before{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(242,236,227,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(242,236,227,.07) 1px,transparent 1px);background-size:48px 48px}
.chip{display:inline-block;border:1.5px solid #123A2A;border-radius:999px;font-weight:600}
"""

ROWS = [("WO2", .22), ("Z1360", .32), ("FT2", .42), ("WT10", .52), ("IL11", .62), ("Z11", .72), ("IL18", .82), ("FL2", .94)]


def tree_svg(W, H):
    """Brad din profile: bare albe cu capete tăiate la 45°, nervuri, umbre; rozetă în vârf; coduri reale NMC."""
    cx = W * .5; top = H * .2; bot = H * .84; rows = len(ROWS)
    gap = (bot - top) / rows; out = []
    out.append('<defs><linearGradient id="pf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
               '<stop offset=".45" stop-color="#F4EFE6"/><stop offset=".55" stop-color="#E3DACB"/><stop offset="1" stop-color="#F8F4EC"/></linearGradient>'
               '<filter id="sh" x="-10%" y="-40%" width="120%" height="200%"><feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="#06261A" flood-opacity=".45"/></filter></defs>')
    # trunchi
    tw, th = W * .07, H * .08
    out.append(f'<rect x="{cx-tw/2:.1f}" y="{bot:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="url(#pf)" filter="url(#sh)"/>')
    for i, (code, f) in enumerate(ROWS):
        w = W * .78 * f; h = gap * .62; y = top + i * gap + gap * .2; x = cx - w / 2; d = h * .9
        out.append(f'<polygon points="{x:.1f},{y:.1f} {x+w:.1f},{y:.1f} {x+w-d:.1f},{y+h:.1f} {x+d:.1f},{y+h:.1f}" fill="url(#pf)" filter="url(#sh)"/>')
        for k, a in enumerate((.22, .38, .7)):
            yy = y + h * a
            out.append(f'<line x1="{x+d*a:.1f}" y1="{yy:.1f}" x2="{x+w-d*a:.1f}" y2="{yy:.1f}" stroke="#CFC4B1" stroke-width="{1.4 if k!=1 else 2.2}"/>')
        # etichetă cod, ca într-un catalog
        side = 1 if i % 2 == 0 else -1
        lx = cx + side * (w / 2 + W * .035)
        out.append(f'<line x1="{cx+side*(w/2-d*.4):.1f}" y1="{y+h/2:.1f}" x2="{lx-side*6:.1f}" y2="{y+h/2:.1f}" stroke="#9CC3AC" stroke-width="1.4" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{lx:.1f}" y="{y+h/2+6:.1f}" text-anchor="{"start" if side>0 else "end"}" font-family="IBM Plex Mono" font-size="{max(14,W*.022):.0f}" fill="#CFE3D6" letter-spacing="2">{code}</text>')
        # globuri: cercuri mici salvie / ivoriu sub bare
        if i in (1, 3, 5, 6):
            for j, fx in enumerate((-.3, .25) if i % 2 else (-.12, .34)):
                bx = cx + w * fx; by = y + h + gap * .2
                out.append(f'<line x1="{bx:.1f}" y1="{y+h:.1f}" x2="{bx:.1f}" y2="{by-9:.1f}" stroke="#CFE3D6" stroke-width="1"/>')
                out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{max(8,W*.016):.1f}" fill="{"#9CC3AC" if j else "#F2ECE3"}"/>')
    # rozetă în vârf
    rx, ry, rr = cx, top - gap * .35, gap * .55
    pet = "".join(f'<ellipse cx="{rx:.1f}" cy="{ry-rr*.55:.1f}" rx="{rr*.22:.1f}" ry="{rr*.42:.1f}" fill="url(#pf)" transform="rotate({a} {rx:.1f} {ry:.1f})"/>' for a in range(0, 360, 45))
    out.append(f'<g filter="url(#sh)"><circle cx="{rx:.1f}" cy="{ry:.1f}" r="{rr:.1f}" fill="#F8F4EC"/>{pet}<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{rr*.28:.1f}" fill="#E3DACB"/></g>')
    out.append(f'<text x="{rx+rr+W*.03:.1f}" y="{ry+6:.1f}" font-family="IBM Plex Mono" font-size="{max(14,W*.022):.0f}" fill="#CFE3D6" letter-spacing="2">R15</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="position:absolute;inset:0">{"".join(out)}</svg>'


w, h = 1920, 970
JOBS.append((f"nmc-sarbatori-desktop-{w}x{h}", w, h, NMC_CSS, NMC_FONT + f"""
<div class="panel" style="right:56px;top:56px;width:820px;height:858px;border-radius:36px">{tree_svg(820, 858)}
 <div class="mono" style="position:absolute;left:40px;bottom:34px;font-size:15px;color:#CFE3D6">9 profile · 0 ace căzute</div>
 <div class="mono" style="position:absolute;right:40px;bottom:34px;font-size:15px;color:#9CC3AC">NMC · 2026</div></div>
<div style="position:absolute;left:130px;top:150px;width:860px">
 <img src="../../nmc-video-interior/assets/nmc-logo-alb.png" style="height:44px;display:block;filter:brightness(0) saturate(100%) invert(17%) sepia(26%) saturate(1100%) hue-rotate(108deg) brightness(92%)">
 <div class="k mono" style="font-size:17px;margin-top:96px">Crăciun 2026 · NMC România vă urează</div>
 <div class="h" style="font-size:150px;margin-top:26px">Sărbători<br><span>liniștite.</span></div>
 <div class="s" style="font-size:31px;margin-top:38px;width:720px">Un brad care nu lasă ace.<br>L-am construit din ce știm mai bine: profile.</div>
 <div class="btn" style="font-size:21px;padding:22px 40px;margin-top:46px">Vezi profilele de interior <span>→</span></div>
</div>""", ""))

w, h = 1080, 1350
JOBS.append((f"nmc-sarbatori-mobil-{w}x{h}", w, h, NMC_CSS, NMC_FONT + f"""
<div class="panel" style="left:40px;right:40px;top:40px;height:720px;border-radius:32px">{tree_svg(1000, 720)}
 <img src="../../nmc-video-interior/assets/nmc-logo-alb.png" style="position:absolute;left:36px;top:32px;height:34px">
 <div class="mono" style="position:absolute;left:36px;bottom:28px;font-size:15px;color:#CFE3D6">9 profile · 0 ace căzute</div></div>
<div style="position:absolute;left:80px;right:80px;top:820px">
 <div class="k mono" style="font-size:17px">Crăciun 2026 · NMC România vă urează</div>
 <div class="h" style="font-size:118px;margin-top:20px">Sărbători <span>liniștite.</span></div>
 <div class="s" style="font-size:29px;margin-top:26px">Un brad care nu lasă ace. L-am construit din ce știm mai bine: profile.</div>
 <div class="btn" style="font-size:22px;padding:20px 38px;margin-top:34px">Vezi profilele de interior <span>→</span></div>
</div>""", ""))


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
