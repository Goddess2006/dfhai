"""Video NMC România — „Japandi 2027: Cadru · Umbră · Hotar” (exterior). Facebook Reels + TikTok, 1080x1920, ~35 s.

Pereche cu „Japandi 2027: Lemn · Lumină · Linie” (interior): același stil, fără caractere japoneze.
Capitole: cadru (ancadrament NA102), umbră (cornișă NC104), hotar (capac de gard ST105). Fiecare începe în întuneric
cu un cuvânt, imaginea se deschide ca o ușă shoji, prețul apare ca sigiliu; la final fațada se desenează în tuș.
Prețuri reale cu TVA de pe nmcromania.ro, 05.12.2026 (JSON-LD + blocul de preț, fără oferte).
Calcul: fațadă de 10 m cu 4 ferestre (3 bare NA102 / fereastră), 10 m cornișă, 10 m gard.
Imagini: biblioteca Codex `decoflair-inspiratie-50/imagini/exterior`.
Rulare: python3 build_japandi_exterior.py && node render_japandi_exterior.cjs organic|ads
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
A = "../assets/"

CH = [  # (nr, cuvânt, titlu, haiku, nume vertical, produs, detaliu, buc, preț, unitate, img1, poz1, img2, poz2)
    ("01", "cadru", "Cadru", "Cadru.<br><em>Fereastra devine tablou.</em>", "ANCADRAMENT NA102 · 95 × 30 MM",
     "Ancadrament NA102", "95 × 30 × 2000 mm · fereastră exterior", 12, 71.06, "buc.", "jx-cadru1.jpg", "45% 50%", "jx-cadru2.jpg", "60% 50%"),
    ("02", "umbră", "Umbră", "Umbră.<br><em>O linie trasă de soare.</em>", "CORNIȘĂ EXTERIOR NC104 · 220 × 80 MM",
     "Cornișă exterior NC104", "220 × 80 × 2000 mm", 5, 194.74, "buc.", "jx-umbra1.jpg", "55% 40%", "jx-umbra2.jpg", "45% 50%"),
    ("03", "hotar", "Hotar", "Hotar.<br><em>Unde începe liniștea ta.</em>", "CAPAC DE GARD ST105 · 290 × 65 MM",
     "Capac de gard ST105", "290 × 65 × 2000 mm", 5, 200.59, "buc.", "jx-hotar1.jpg", "40% 40%", "jx-hotar2.jpg", "50% 50%"),
]


def lei(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


TOTAL_LEI = round(sum(c[7] * c[8] for c in CH), 2)
T_IN, T_CH, T_CMP, T_END = 4.8, 6.4, 6.4, 4.6
ST = [T_IN + i * T_CH for i in range(len(CH))]
T_C = T_IN + len(CH) * T_CH
T_E = T_C + T_CMP
TOTAL = round(T_E + T_END, 2)
VARIANTS = {"organic": "Link în bio", "ads": ""}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--sumi:#141311;--sumi2:#1E1C19;--washi:#ECE5D8;--washi2:#E2D9C8;--clay:#B8A48C;--moss:#6E7658;--oak:#A47E5A;--seal:#A8432E}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--sumi);color:var(--washi);font-family:Inter,sans-serif;font-weight:300}
.pic{position:absolute;inset:0;overflow:hidden;opacity:0}
.pic i{position:absolute;inset:-40px;background-size:cover;display:block;filter:saturate(.72) sepia(.14) contrast(1.06) brightness(.9)}
.pic:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,19,17,.55) 0%,rgba(20,19,17,0) 22%,rgba(20,19,17,0) 52%,rgba(20,19,17,.9) 86%,rgba(20,19,17,.97) 100%)}
.slit{position:absolute;top:0;bottom:0;left:50%;width:2px;margin-left:-1px;background:linear-gradient(180deg,rgba(255,230,190,0),rgba(255,236,205,.95) 30%,rgba(255,236,205,.95) 70%,rgba(255,230,190,0));box-shadow:0 0 40px 8px rgba(255,214,160,.35);opacity:0;z-index:4}
.kanji{position:absolute;left:0;right:0;top:700px;text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:400;font-size:250px;line-height:1;color:var(--washi);opacity:0;z-index:6}
.read{position:absolute;left:0;right:0;top:1010px;text-align:center;font-size:26px;letter-spacing:14px;color:#CDBBA0;opacity:0;z-index:6}
.vert{position:absolute;right:70px;top:300px;writing-mode:vertical-rl;font-size:22px;letter-spacing:9px;color:rgba(236,229,216,.85);opacity:0;z-index:6}
.haiku{position:absolute;left:80px;right:200px;top:1330px;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:92px;line-height:1.02;color:var(--washi);opacity:0;z-index:6;text-shadow:0 4px 30px rgba(0,0,0,.5)}
.haiku em{font-style:italic;font-weight:400;font-size:62px;color:#E3D6C0}
.price{position:absolute;left:80px;top:1640px;display:flex;align-items:center;gap:30px;opacity:0;z-index:6}
.seal{width:170px;height:170px;background:var(--seal);color:#F6EEE2;border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:inset 0 0 0 5px rgba(246,238,226,.2),inset 0 0 22px rgba(0,0,0,.25);transform:rotate(-4deg)}
.seal b{font-size:44px;font-weight:600;letter-spacing:-1px;line-height:1}
.seal span{font-size:17px;letter-spacing:5px;margin-top:8px}
.pinfo{font-size:25px;line-height:1.5;color:#D9CFBF}
.pinfo b{display:block;font-weight:600;font-size:30px;color:var(--washi);letter-spacing:1px}
.logo{position:absolute;left:80px;top:120px;height:40px;z-index:8;opacity:.9}
.chap{position:absolute;right:80px;top:126px;z-index:8;font-size:20px;letter-spacing:8px;color:var(--clay)}
.intro{position:absolute;left:0;right:0;text-align:center;font-family:'Cormorant Garamond',serif;opacity:0;z-index:6}
#i1{top:1300px;font-size:30px;letter-spacing:12px;font-family:Inter,sans-serif;font-weight:300;color:var(--clay)}
#i2{top:1370px;font-size:104px;font-weight:500;line-height:1.02}
#i2 em{font-style:italic;font-weight:400}
#cmp{position:absolute;inset:0;background:var(--washi);color:var(--sumi);opacity:0;z-index:20;display:none}
#cmp:before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,rgba(255,252,244,.7),rgba(255,252,244,0) 65%),linear-gradient(180deg,rgba(184,164,140,0) 60%,rgba(184,164,140,.18))}
#cmp .t{position:absolute;left:80px;top:220px;font-size:22px;letter-spacing:10px;color:#7B6F60}
#cmp .h{position:absolute;left:80px;top:270px;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:96px;line-height:1}
#cmp .h em{font-style:italic;font-weight:400;color:var(--moss)}
#cmp svg{position:absolute;left:80px;top:485px;width:920px;height:640px}
.ln{fill:none;stroke:var(--sumi);stroke-linecap:round}
.list{position:absolute;left:80px;right:80px;top:1150px}
.it{display:flex;align-items:baseline;gap:22px;padding:20px 0;border-bottom:1px solid rgba(20,19,17,.18);opacity:0}
.it .k{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:40px;width:56px;color:var(--moss)}
.it .n{font-size:30px;font-weight:500}
.it .n small{display:block;font-size:20px;color:#7B6F60;font-weight:300;margin-top:4px}
.it .v{margin-left:auto;font-size:30px;font-weight:500;white-space:nowrap}
.it .v small{font-size:20px;color:#7B6F60;font-weight:300}
.sum{position:absolute;left:80px;right:80px;top:1560px;display:flex;align-items:center;justify-content:space-between;opacity:0}
.sum .l{font-size:24px;letter-spacing:8px;color:#7B6F60}
.sum .l b{display:block;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:60px;letter-spacing:0;color:var(--sumi);margin-top:6px}
.sum .seal{width:250px;height:250px;transform:rotate(-6deg)}
.sum .seal b{font-size:56px}
.fn{position:absolute;left:80px;right:80px;top:1845px;font-size:19px;color:#7B6F60;opacity:0}
#end{position:absolute;inset:0;background:var(--sumi);display:none;z-index:30}
#end .k{position:absolute;left:0;right:0;top:500px;text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:400;font-size:58px;letter-spacing:3px;color:rgba(236,229,216,.38)}
#end img{position:absolute;left:50%;top:700px;width:280px;margin-left:-140px}
#end .h{position:absolute;left:0;right:0;top:860px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:100px;line-height:1.02}
#end .h em{font-style:italic;font-weight:400;color:#D9C9AE}
#end .u{position:absolute;left:170px;right:170px;top:1150px;text-align:center;font-size:42px;font-weight:500;letter-spacing:2px;padding:24px 0;border:1.5px solid rgba(236,229,216,.6);border-radius:70px}
#end .f{position:absolute;left:0;right:0;top:1300px;text-align:center;font-size:22px;letter-spacing:6px;color:var(--clay)}
#end .s{position:absolute;left:0;right:0;top:1360px;text-align:center;font-size:22px;letter-spacing:6px;color:#8C8273}
#grain{position:absolute;inset:-200px;background:url(../assets/grain.png);background-size:540px 960px;opacity:.07;mix-blend-mode:overlay;z-index:50;pointer-events:none}
"""

JS = r"""
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3);
const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.8,dist=30,blur=10){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;el.style.filter=`blur(${(1-k)*blur}px)`;return k}
function fade(el,t,a,b,d=.5){el.style.opacity=+el.style.opacity*(1-seg(t,b-d,b));}
window.TOTAL=TOTAL;
window.setT=function(t){
  $('#grain').style.transform=`translate(${(Math.floor(t*24)*37)%200-100}px,${(Math.floor(t*24)*53)%200-100}px)`;
  // INTRO: fantă de lumină, apoi lemnul se deschide ca un shoji
  const P=$$('.pic'), K=$$('.kanji'), R=$$('.read'), V=$$('.vert'), H=$$('.haiku'), PR=$$('.price'), SL=$$('.slit');
  function shoji(pic,slit,a,d,end){ // a: începe fanta; d: deschiderea; end: sfârșitul cadrului
    const s1=seg(t,a,a+.5), o=io(seg(t,a+.5,a+.5+d));
    slit.style.opacity=s1*(1-seg(t,a+.5+d*.6,a+.5+d));
    slit.style.transform=`scaleY(${.2+.8*out(s1)})`;
    pic.style.opacity=t<a+.45?0:(1-seg(t,end-.6,end));
    const g=50-50*o; pic.style.clipPath=`inset(0 ${g}% 0 ${g}%)`;
    pic.querySelector('i').style.transform=`scale(${1.16-.1*seg(t,a,end)})`;
  }
  // intro
  shoji(P[0],SL[0],.6,1.6,T_IN+.3);
  up($('#i1'),t,1.6,.9,16); fade($('#i1'),t,0,T_IN-.2,.6);
  up($('#i2'),t,2.3,1.0,26,14); fade($('#i2'),t,0,T_IN-.2,.6);
  // capitole
  CHS.forEach((a,i)=>{
    const end=a+T_CH, p1=P[1+2*i], p2=P[2+2*i];
    // caracterul în întuneric
    const kk=up(K[i],t,a+.1,.7,0,18); K[i].style.opacity=kk*(1-seg(t,a+1.2,a+1.7)); K[i].style.transform=`scale(${1+.06*seg(t,a,a+1.7)})`;
    up(R[i],t,a+.4,.6,0,6); R[i].style.opacity=+R[i].style.opacity*(1-seg(t,a+1.2,a+1.6));
    shoji(p1,SL[1+i],a+1.1,1.3,a+3.9);
    p2.style.opacity=out(seg(t,a+3.3,a+4.1))*(1-seg(t,end-.45,end)); p2.querySelector('i').style.filter=`saturate(.72) sepia(.14) contrast(1.06) brightness(.9) blur(${(1-out(seg(t,a+3.3,a+4.2)))*14}px)`;
    p2.querySelector('i').style.transform=`scale(${1.1-.06*seg(t,a+3.3,end)})`;
    up(V[i],t,a+2.3,.9,-40,4); fade(V[i],t,0,end-.1,.5);
    up(H[i],t,a+2.6,1.0,24,12); fade(H[i],t,0,end-.1,.5);
    // sigiliul: cade și se așază
    const sk=seg(t,a+4.0,a+4.35); const pe=PR[i]; pe.style.opacity=sk>0?1:0;
    const s=pe.querySelector('.seal'); s.style.transform=`rotate(-4deg) scale(${1.5-.5*out(sk)})`; s.style.opacity=out(sk);
    const inf=pe.querySelector('.pinfo'); up(inf,t,a+4.3,.6,10,4); fade(pe,t,0,end-.1,.5);
  });
  const chi=CHS.findIndex((a,i)=>t>=a&&t<a+T_CH);
  $('.chap').textContent= chi>=0? `0${chi+1} / 03`:'';
  // compoziția: peretele se desenează în tuș
  const C=$('#cmp'); C.style.display=t>=T_C-.5?'block':'none'; C.style.opacity=out(seg(t,T_C-.5,T_C+.2));
  up($('#cmp .t'),t,T_C+.1,.6,10); up($('#cmp .h'),t,T_C+.3,.8,20,8);
  $$('.ln').forEach(l=>{const L=+l.dataset.len, a=T_C+ +l.dataset.a, d=+l.dataset.d; l.style.strokeDasharray=L; l.style.strokeDashoffset=L*(1-io(seg(t,a,a+d)));});
  $('#glow').style.opacity=out(seg(t,T_C+2.0,T_C+2.8));
  $$('.lbl').forEach(l=>{const a=T_C+ +l.dataset.a; l.style.opacity=out(seg(t,a,a+.5));});
  $$('.it').forEach((r,i)=>up(r,t,T_C+1.0+i*.55,.6,14,4));
  const sm=$('.sum'); sm.style.opacity=t>=T_C+3.0?1:0; up(sm.querySelector('.l'),t,T_C+3.0,.6,12,4);
  const ss=seg(t,T_C+3.6,T_C+3.95); const s2=sm.querySelector('.seal'); s2.style.opacity=out(ss); s2.style.transform=`rotate(-6deg) scale(${1.6-.6*out(ss)})`;
  $('#tv').textContent=(TOTAL_LEI*out(seg(t,T_C+3.6,T_C+4.6))).toLocaleString('ro-RO',{minimumFractionDigits:2,maximumFractionDigits:2});
  up($('.fn'),t,T_C+4.4,.5,6,2);
  // final
  const E=$('#end'); E.style.display=t>=T_E-.5?'block':'none'; E.style.opacity=out(seg(t,T_E-.5,T_E+.2));
  up($('#end .k'),t,T_E+.1,1.0,0,16); up($('#end img'),t,T_E+.5,.7,14); up($('#end .h'),t,T_E+.8,1.0,24,12);
  up($('#end .u'),t,T_E+1.6,.7,14); up($('#end .f'),t,T_E+2.1,.6,8); up($('#end .s'),t,T_E+2.4,.6,8);
};
"""


def svg():
    # fațadă de 10 m la scară 64 px/m, gard în față
    parts = []
    def ln(d, L, a, dd, w=2.2):
        parts.append(f'<path class="ln" d="{d}" stroke-width="{w}" data-len="{L}" data-a="{a}" data-d="{dd}"/>')
    hx, hy, hw, hh = 140, 120, 640, 330
    ln(f"M{hx} {hy} H{hx+hw} V{hy+hh} H{hx} Z", 2 * (hw + hh), 0.2, 1.0, 1.6)
    for k in range(4):
        cx = hx + hw * (k + .5) / 4
        wx, wy, ww, wh = cx - 38, 220, 77, 110
        ln(f"M{wx} {wy} H{wx+ww} V{wy+wh} H{wx} Z", 2 * (ww + wh), round(0.9 + k * .1, 2), .5, 1.2)
        ln(f"M{wx-9} {wy-9} H{wx+ww+9} V{wy+wh+9} H{wx-9} Z", 2 * (ww + wh + 36), round(1.25 + k * .12, 2), .5, 3)
    ln(f"M{hx-18} {hy} H{hx+hw+18}", hw + 36, 1.85, .5, 3.4)
    ln(f"M{hx-10} {hy+12} H{hx+hw+10}", hw + 20, 1.95, .5, 2)
    glow = f'<rect id="glow" x="{hx}" y="{hy+14}" width="{hw}" height="46" fill="url(#gl)" opacity="0"/>'
    gx, gy, gw, gh = 60, 480, 800, 80
    ln(f"M{gx} {gy+gh} V{gy} H{gx+gw} V{gy+gh}", 2 * gh + gw, 2.3, .5, 1.6)
    ln(f"M{gx-12} {gy} H{gx+gw+12}", gw + 24, 2.55, .45, 3.6)
    ln(f"M20 {gy+gh} H900", 880, 2.6, .4, 1.2)
    lbl = lambda x, y, a, t, anchor="start": f'<text class="lbl" x="{x}" y="{y}" data-a="{a}" text-anchor="{anchor}" font-family="Inter" font-size="22" letter-spacing="4" fill="#4A4238" opacity="0">{t}</text>'
    labels = (lbl(hx - 18, hy - 18, 2.0, "CORNIȘĂ NC104") + lbl(460, gy + gh + 40, 1.6, "ANCADRAMENT NA102", "middle")
              + lbl(gx, gy + gh + 40, 2.7, "CAPAC ST105") + lbl(gx + gw, gy + gh + 40, 2.7, "10 M", "end"))
    return (f'<svg viewBox="0 0 920 640"><defs><linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B342C" stop-opacity=".38"/>'
            f'<stop offset="1" stop-color="#3B342C" stop-opacity="0"/></linearGradient></defs>{glow}{"".join(parts)}{labels}</svg>')


def page(foot):
    pics = [("jx-intro.jpg", "40% 50%")]
    for c in CH:
        pics += [(c[10], c[11]), (c[12], c[13])]
    items = "".join(f'<div class="it"><div class="k">{c[0]}</div><div class="n">{c[7]} × {c[5]}<small>{c[6]}</small></div>'
                    f'<div class="v">{lei(c[7] * c[8])} <small>lei</small></div></div>' for c in CH)
    chap = ""
    for c in CH:
        chap += (f'<div class="kanji">{c[1]}</div><div class="read">{c[0]} / 03</div><div class="vert">{c[4]}</div>'
                 f'<div class="haiku">{c[3]}</div><div class="price"><div class="seal"><b>{lei(c[8])}</b><span>LEI</span></div>'
                 f'<div class="pinfo"><b>{c[5]}</b>{c[6]}<br>preț / {c[9]} · nmcromania.ro, cu TVA</div></div>')
    return f"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;1,400&family=Inter:wght@300;500;600&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>
{''.join(f'<div class="pic"><i style="background-image:url({A}{p});background-position:{pos}"></i></div>' for p, pos in pics)}
{''.join('<div class="slit"></div>' for _ in range(1 + len(CH)))}
<img class="logo" src="{A}nmc-logo-alb.png"><div class="chap"></div>
<div class="intro" id="i1">JAPANDI · EXTERIOR · 2027</div>
<div class="intro" id="i2">Casele frumoase nu strigă.<br><em>Se văd de departe.</em></div>
{chap}
<div id="cmp"><div class="t">FAȚADĂ JAPANDI · 10 M</div><div class="h">Trei gesturi.<br><em>O casă liniștită.</em></div>
{svg()}<div class="list">{items}</div>
<div class="sum"><div class="l">TOTAL FAȚADĂ<b>Cadru · Umbră · Hotar</b></div><div class="seal"><b id="tv">0,00</b><span>LEI</span></div></div>
<div class="fn">12 ancadramente (4 ferestre), 5 cornișe și 5 capace de gard pentru o fațadă de 10 m. Fără adeziv, vopsea și manoperă. Prețuri cu TVA.</div></div>
<div id="end"><div class="k">cadru · umbră · hotar</div><img src="{A}nmc-logo-alb.png"><div class="h">Mai puțin.<br><em>Dar perfect.</em></div>
<div class="u">nmcromania.ro</div><div class="f">CONSULTANȚĂ GRATUITĂ · 021 319 35 35</div><div class="s">{foot.upper() if foot else 'REZISTENTE LA UV, PLOAIE ȘI ÎNGHEȚ'}</div></div>
<div id="grain"></div>
<script>const CHS={json.dumps(ST)};const T_IN={T_IN};const T_CH={T_CH};const T_C={T_C};const T_E={T_E};const TOTAL={TOTAL};const TOTAL_LEI={TOTAL_LEI};{JS}
setT(0);</script></body></html>"""


for v, foot in VARIANTS.items():
    (ROOT / "reel" / f"nmc-japandi-exterior-{v}.html").write_text(page(foot), encoding="utf-8")
print("OK", TOTAL, "s · total", lei(TOTAL_LEI), "lei")
