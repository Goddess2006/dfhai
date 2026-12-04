"""Video NMC România — „Ghicește prețul” #2 (Colecția Interior, alte produse). Facebook Reels + TikTok, 1080x1920, ~33 s.

Format nou, interactiv (joc): 5 runde. Ambient real cu detaliul evidențiat → „Cât costă?” → 3 variante A/B/C → 3-2-1 →
dezvăluirea prețului REAL de pe nmcromania.ro (cu TVA, JSON-LD + blocul de preț, 04.12.2026). Variantele greșite sunt doar
opțiuni de joc. Final: „Câte ai ghicit? Scrie în comentarii.” Stil luminos (ivoire + verde NMC), diferit de reel-urile anterioare.
Rulare: python3 build_ghiceste.py && node render_ghiceste.cjs organic|ads
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
A = "../assets/"

# (ambient, încadrare, spot x%, spot y%, nume produs, detaliu, opțiuni, index corect, imagine produs, unitate)
ROUNDS = [  # ediția #2 interior — prețuri reale nmcromania.ro, 04.12.2026 (JSON-LD + blocul de preț)
    ("a-fl2.jpg", "50% 70%", 33, 67, "Plintă polimer dur FL2", "120 × 15 × 2000 mm", ["59,90", "126,13", "219,00"], 1, "p-fl2.jpg", "buc."),
    ("a-il11.jpg", "50% 60%", 85, 77, "Plintă Wallstyl IL11", "80 × 20 × 2000 mm · pentru bandă LED", ["89,90", "149,50", "210,36"], 2, "p-il11.jpg", "buc."),
    ("a2-cornisa.jpg", "50% 0%", 50, 12, "Cornișă decorativă Z11", "148 × 69 × 2000 mm · poliuretan", ["292,47", "139,90", "459,00"], 0, "p-z11.jpg", "buc."),
    ("a-tapet.jpg", "45% 40%", 25, 30, "Tapet Carrara Best 82671", "tapet de perete", ["349,90", "750,20", "1.290,00"], 1, "p-t82671.jpg", "rolă"),
    ("a2-brau.jpg", "50% 50%", 24, 55, "Brâu decorativ Z1360", "60 × 15 × 2000 mm", ["49,90", "249,00", "120,21"], 2, "p-z1360.jpg", "buc."),
]
INTRO = 2.8
RD = 5.4
OUTRO = 4.8
TOTAL = round(INTRO + RD * len(ROUNDS) + OUTRO, 2)
VARIANTS = {"organic": "Toate prețurile: link în bio", "ads": ""}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--ivory:#F2ECE3;--ivory2:#E8E0D3;--night:#0B100E;--forest:#123A2A;--forest2:#1C5A40;--forest3:#2E7A57;--sage:#9CC3AC;--muted:#6F6B65;--gold:#C9A24B}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ivory);color:var(--night);font-family:Inter,sans-serif}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(18,58,42,.08) 1.5px,transparent 1.5px);background-size:28px 28px}
.logo{position:absolute;left:60px;top:120px;height:44px;filter:brightness(0)}
.round{position:absolute;right:60px;top:118px;font-size:22px;font-weight:700;letter-spacing:4px;padding:12px 22px;border-radius:40px;background:var(--forest);color:var(--ivory)}
.card{position:absolute;left:60px;right:60px;top:220px;height:680px;border-radius:36px;overflow:hidden;box-shadow:0 30px 70px rgba(18,58,42,.22)}
.card .ph{position:absolute;inset:-20px;background-size:cover}
.card .dim{position:absolute;inset:0;background:rgba(11,16,14,.35)}
.spot{position:absolute;width:190px;height:190px;margin:-95px 0 0 -95px;border-radius:50%;border:5px solid #fff;box-shadow:0 0 0 2000px rgba(11,16,14,.45),0 0 40px rgba(255,255,255,.7)}
.spot b{position:absolute;left:50%;top:-58px;transform:translateX(-50%);white-space:nowrap;font-size:20px;font-weight:700;letter-spacing:3px;background:#fff;color:var(--forest);padding:8px 14px;border-radius:30px}
.spot.below b{top:auto;bottom:-58px}
.q{position:absolute;left:60px;right:240px;top:935px;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:96px;line-height:1}
.pn{position:absolute;left:62px;right:240px;top:1040px;font-size:26px;font-weight:600;color:var(--muted)}
.cd{position:absolute;right:60px;top:925px;width:150px;height:150px}
.cd svg{position:absolute;inset:0}
.cd span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:700;color:var(--forest)}
.opts{position:absolute;left:60px;right:60px;top:1110px}
.opt{position:relative;height:104px;margin-bottom:18px;border-radius:26px;background:#fff;display:flex;align-items:center;padding:0 30px;gap:26px;box-shadow:0 10px 30px rgba(18,58,42,.10);border:3px solid transparent}
.opt .l{width:58px;height:58px;border-radius:50%;background:var(--ivory2);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:28px;color:var(--forest)}
.opt .v{font-size:46px;font-weight:700;letter-spacing:-1px}
.opt .v small{font-size:24px;font-weight:600;color:var(--muted);margin-left:6px}
.opt .ok{position:absolute;right:30px;font-size:24px;font-weight:700;letter-spacing:2px;color:#fff;opacity:0}
.opt.win{background:var(--forest2);color:#fff;border-color:var(--forest3)}
.opt.win .l{background:#fff}
.opt.win .v small{color:var(--sage)}
.note{position:absolute;left:0;right:0;top:1480px;text-align:center;font-size:21px;font-weight:600;color:var(--muted);letter-spacing:1px}
.pc{position:absolute;left:30px;top:30px;display:flex;align-items:center;gap:18px;background:rgba(255,255,255,.96);border-radius:20px;padding:12px 22px 12px 12px;box-shadow:0 18px 40px rgba(0,0,0,.25)}
.pc .im{width:110px;height:110px;border-radius:12px;background:#fff center/contain no-repeat}
.pc .n{font-size:24px;font-weight:700}
.pc .d{font-size:17px;color:var(--muted);margin-top:4px}
.sc{position:absolute;inset:0;display:none;background:var(--ivory)}
/* intro / outro */
.big{position:absolute;left:60px;right:60px;font-family:'Cormorant Garamond',serif;font-weight:600;line-height:.98}
.chip{display:inline-block;padding:14px 26px;border-radius:40px;background:var(--forest);color:var(--ivory);font-size:26px;font-weight:700;letter-spacing:4px}
.tags{position:absolute;left:60px;right:60px;display:flex;flex-wrap:wrap;gap:14px}
.tags span{padding:12px 20px;border-radius:30px;background:#fff;font-size:24px;font-weight:600;box-shadow:0 8px 20px rgba(18,58,42,.08)}
.url{display:inline-block;padding:24px 44px;border-radius:60px;background:var(--forest2);color:#fff;font-size:44px;font-weight:700}
#grain{position:absolute;inset:-200px;background:url(../assets/grain.png);background-size:540px 960px;opacity:.05;mix-blend-mode:multiply;z-index:50;pointer-events:none}
"""

JS = r"""
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3);
const ease=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=x=>{x=cl(x);const c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.45,dist=40){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;return k}
function pop(el,t,a,d=.45){const k=seg(t,a,a+d);el.style.opacity=cl(k*2);el.style.transform=`scale(${.6+.4*back(k)})`;return k}
window.TOTAL=TOTAL;
window.setT=function(t){
  $('#grain').style.transform=`translate(${(Math.floor(t*24)*37)%200-100}px,${(Math.floor(t*24)*53)%200-100}px)`;
  // intro
  const I=$('#intro'); I.style.display=t<INTRO+.3?'block':'none';
  I.style.opacity=1-seg(t,INTRO-.1,INTRO+.3);
  up($('#i1'),t,.1,.5); pop($('#i2'),t,.6,.5); up($('#i3'),t,1.0,.5); up($('#i4'),t,1.4,.5);
  // runde
  RD_.forEach((r,i)=>{const a=INTRO+i*RDUR, e=a+RDUR, el=$('#r'+i);
    const on=t>=a-.25&&t<e+.05; el.style.display=on?'block':'none'; if(!on) return; el.style.zIndex=10+i;
    el.style.opacity=1; el.style.transform=`translateX(${(1-ease(seg(t,a-.25,a+.2)))*1080}px)`; el.style.boxShadow='-30px 0 60px rgba(18,58,42,.18)';
    const lt=t-a;
    el.querySelector('.ph').style.transform=`scale(${1.04+.10*seg(lt,0,RDUR)})`;
    // spot: apare, pulsează
    const sp=el.querySelector('.spot'); const sk=seg(lt,.2,.6); sp.style.opacity=cl(sk*2)*(1-seg(lt,3.35,3.7)); sp.style.transform=`scale(${(1.8-.8*out(sk))*(1+.04*Math.sin(t*7))})`;
    up(el.querySelector('.q'),t,a+.15,.4,30); up(el.querySelector('.pn'),t,a+.3,.4,20);
    el.querySelectorAll('.opt').forEach((o,j)=>{up(o,t,a+.55+j*.12,.35,30);});
    // numărătoare 3-2-1 (1,0 → 3,2 s)
    const cdk=seg(lt,1.1,3.2); const cd=el.querySelector('.cd'); cd.style.opacity=lt>1.0&&lt<3.4?1:0;
    el.querySelector('.cd circle.p').style.strokeDashoffset=(1-cdk)*440;
    el.querySelector('.cd span').textContent= cdk<1/3?'3':cdk<2/3?'2':'1';
    // dezvăluire
    const rv=seg(lt,3.25,3.55);
    el.querySelectorAll('.opt').forEach((o,j)=>{ if(j==RD_[i]){ if(rv>0){o.classList.add('win'); o.style.transform=`scale(${1+.05*Math.sin(Math.PI*rv)})`; o.querySelector('.ok').style.opacity=rv;} else {o.classList.remove('win'); o.querySelector('.ok').style.opacity=0;} }
      else if(rv>0){o.style.opacity=1-.65*rv;} });
    up(el.querySelector('.note'),t,a+3.4,.4,10);
    const pc=el.querySelector('.pc'); const pk=seg(lt,3.55,4.0); pc.style.opacity=cl(pk*2); pc.style.transform=`translateY(${(1-out(pk))*-30}px)`;
    el.querySelector('.card .dim').style.opacity=1-rv;
  });
  // outro
  const T0=INTRO+RD_.length*RDUR, O=$('#outro'); O.style.display=t>=T0-.2?'block':'none'; O.style.opacity=out(seg(t,T0-.2,T0+.2));
  up($('#o1'),t,T0+.1,.5); up($('#o2'),t,T0+.5,.5); pop($('#o3'),t,T0+1.2,.5); up($('#o4'),t,T0+1.8,.5); up($('#o5'),t,T0+2.3,.5);
};
"""

CD_SVG = '<svg viewBox="0 0 150 150"><circle cx="75" cy="75" r="70" fill="#fff" stroke="#E8E0D3" stroke-width="8"/><circle class="p" cx="75" cy="75" r="70" fill="none" stroke="#1C5A40" stroke-width="8" stroke-linecap="round" stroke-dasharray="440" stroke-dashoffset="440" transform="rotate(-90 75 75)"/></svg>'


def rnd(i, r):
    img, pos, sx, sy, name, det, opts, win, pimg, unit = r
    o = "".join(f'<div class="opt"><div class="l">{"ABC"[j]}</div><div class="v">{v}<small>lei / {unit}</small></div><div class="ok">✓ CORECT</div></div>' for j, v in enumerate(opts))
    return f"""<div class="sc" id="r{i}"><div class="dots"></div><img class="logo" src="{A}nmc-logo-alb.png"><div class="round">RUNDA {i + 1}/5</div>
<div class="card"><div class="ph" style="background-image:url({A}{img});background-position:{pos}"></div><div class="dim"></div>
<div class="spot{' below' if sy < 25 else ''}" style="left:{sx}%;top:{sy}%"><b>ACEST DETALIU</b></div>
<div class="pc" style="opacity:0"><div class="im" style="background-image:url({A}{pimg})"></div><div><div class="n">{name}</div><div class="d">{det}</div></div></div></div>
<div class="q">Cât costă?</div><div class="pn">{name}</div><div class="cd">{CD_SVG}<span>3</span></div>
<div class="opts">{o}</div><div class="note">Preț real pe nmcromania.ro, cu TVA</div></div>"""


for v, foot in VARIANTS.items():
    page = f"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Inter:wght@500;600;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="sc" id="intro" style="display:block"><div class="dots"></div><img class="logo" src="{A}nmc-logo-alb.png">
 <div class="big" id="i1" style="top:520px;font-size:150px">Ghicește<br>prețul.</div>
 <div style="position:absolute;left:60px;top:860px" id="i2"><span class="chip">COLECȚIA INTERIOR · EDIȚIA #2</span></div>
 <div class="big" id="i3" style="top:980px;font-size:64px;color:#1C5A40">5 detalii. 5 prețuri.<br>Câte ghicești?</div>
 <div class="tags" id="i4" style="top:1200px"><span>Plintă înaltă</span><span>Plintă LED</span><span>Cornișă</span><span>Tapet</span><span>Brâu</span></div></div>
{''.join(rnd(i, r) for i, r in enumerate(ROUNDS))}
<div class="sc" id="outro"><div class="dots"></div><img class="logo" src="{A}nmc-logo-alb.png">
 <div class="big" id="o1" style="top:420px;font-size:128px">Câte ai<br>ghicit?</div>
 <div class="big" id="o2" style="top:700px;font-size:56px;color:#1C5A40">Scrie scorul în comentarii 👇</div>
 <div style="position:absolute;left:60px;top:860px" id="o3"><span class="url">nmcromania.ro</span></div>
 <div id="o4" style="position:absolute;left:60px;right:60px;top:1010px;font-size:30px;line-height:1.5;font-weight:500">Profile decorative de interior · livrare imediată<br>pentru produsele din stoc · Consultanță gratuită <b>021&nbsp;319&nbsp;35&nbsp;35</b></div>
 <div id="o5" style="position:absolute;left:60px;top:1160px;font-size:24px;font-weight:600;color:#6F6B65;letter-spacing:2px">{foot}</div></div>
<div id="grain"></div>
<script>const RD_={json.dumps([r[7] for r in ROUNDS])};const INTRO={INTRO};const RDUR={RD};const TOTAL={TOTAL};{JS}
setT(0);</script></body></html>"""
    (ROOT / "reel" / f"nmc-ghiceste-int2-{v}.html").write_text(page, encoding="utf-8")
print("OK", TOTAL, "s")
