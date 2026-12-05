"""Video NMC România — „Rețeta unui perete complet” (interior). Facebook Reels + TikTok, 1080x1920, ~33 s.

Abordare nouă (format „rețetă”): un perete gol, apoi ingredientele pe rând — plintă, brâu pentru chenare, cornișă —
fiecare cu ambient + fotografia produsului; o fișă de rețetă se completează (cantitate × preț), apoi rezultatul și totalul.
Produse alese după stocul mare de pe nmcromania.ro (indicator pentru produse care se vând mai greu; nu avem date de vânzări):
FL2 (1.073 buc.), Z1360 (179 buc.), WT10 (364 buc.). Prețuri reale cu TVA, 04.12.2026 (JSON-LD + blocul de preț).
Calcul pentru un perete de 4 m cu 2 chenare de 90 × 150 cm; profilele au 2 m.
Rulare: python3 build_reteta.py && node render_reteta.cjs organic|ads
"""
from pathlib import Path
import json, math

ROOT = Path(__file__).resolve().parent
A = "../assets/"

DET = [("cx-plinta-det.jpg", "50% 60%"), ("cx-usa.jpg", "50% 40%"), ("cx-cornisa-det.jpg", "50% 55%")]  # primul cadru al fiecărui ingredient (imagini Codex)
RES = [("cx-living.jpg", "50% 30%"), ("cx-biblioteca.jpg", "50% 30%"), ("cx-birou.jpg", "50% 30%"), ("cx-scafa.jpg", "50% 20%"), ("cx-baie.jpg", "50% 30%")]
ING = [  # (nr, nume, detaliu, buc, preț, poză produs, ambient, încadrare, replică ambient)
    ("01", "Plintă FL2", "120 × 15 × 2000 mm · polimer dur", 2, 126.13, "p-fl2.jpg", "cx-hol.jpg", "50% 70%", "Jos, o plintă înaltă.<br>Camera pare finisată."),
    ("02", "Brâu Z1360", "60 × 15 × 2000 mm · pentru 2 chenare", 5, 120.21, "p-z1360.jpg", "cx-dormitor.jpg", "50% 35%", "La mijloc, chenare.<br>Peretele capătă proporție."),
    ("03", "Cornișă WT10", "84 × 84 × 2000 mm · polimer dur", 2, 148.56, "p-wt10.jpg", "cx-dining.jpg", "50% 12%", "Sus, cornișa.<br>Linia care leagă totul."),
]


def lei(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


TOTAL_LEI = round(sum(i[3] * i[4] for i in ING), 2)

T_HOOK, T_ING, T_RES, T_TOT, T_END = 3.4, 5.0, 5.2, 4.4, 4.4
STARTS = [T_HOOK + i * T_ING for i in range(len(ING))]
T_R = T_HOOK + len(ING) * T_ING
T_T = T_R + T_RES
T_E = T_T + T_TOT
TOTAL = round(T_E + T_END, 2)
VARIANTS = {"organic": "Link în bio", "ads": ""}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--ivory:#F2ECE3;--night:#0B100E;--forest:#123A2A;--forest2:#1C5A40;--forest3:#2E7A57;--sage:#9CC3AC;--muted:#A39E95}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--forest);color:var(--ivory);font-family:Inter,sans-serif}
.ph{position:absolute;left:0;right:0;top:0;height:1080px;overflow:hidden}
.ph i{position:absolute;inset:-30px;background-size:cover;display:block;opacity:0}
.ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,16,14,.55) 0%,rgba(11,16,14,0) 25%,rgba(11,16,14,0) 70%,rgba(18,58,42,.95) 100%)}
.logo{position:absolute;left:60px;top:120px;height:44px;z-index:5}
.tagR{position:absolute;right:60px;top:118px;z-index:5;font-size:21px;font-weight:700;letter-spacing:4px;padding:12px 20px;border-radius:40px;background:rgba(242,236,227,.92);color:var(--forest)}
.line{position:absolute;left:60px;right:60px;top:880px;z-index:6;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:70px;line-height:1.02;text-shadow:0 4px 24px rgba(0,0,0,.6)}
.big{position:absolute;right:56px;top:180px;z-index:6;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:220px;line-height:1;color:rgba(242,236,227,.92);text-shadow:0 8px 40px rgba(0,0,0,.4)}
.card{position:absolute;left:44px;right:44px;top:1090px;bottom:60px;background:var(--ivory);color:var(--night);border-radius:34px;padding:38px 40px;box-shadow:0 -10px 60px rgba(0,0,0,.25)}
.card h3{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:52px;line-height:1;color:var(--forest)}
.card .sub{font-size:22px;color:#6F6B65;font-weight:600;letter-spacing:2px;text-transform:uppercase;margin-top:8px}
.row{display:flex;align-items:center;gap:20px;margin-top:22px;padding:14px 16px;border-radius:20px;background:#fff;box-shadow:0 6px 18px rgba(18,58,42,.08);opacity:.25}
.row .im{width:92px;height:92px;border-radius:12px;background:#fff center/contain no-repeat;flex:0 0 92px;border:1px solid #eee}
.row .n{font-size:30px;font-weight:700}
.row .d{font-size:18px;color:#6F6B65;margin-top:3px}
.row .q{margin-left:auto;text-align:right;white-space:nowrap}
.row .q b{display:block;font-size:30px;font-weight:700;color:var(--forest2)}
.row .q span{font-size:19px;color:#6F6B65}
.chk{width:44px;height:44px;border-radius:50%;border:3px solid #cfc7b8;flex:0 0 44px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#fff;font-size:24px}
.row.on .chk{background:var(--forest2);border-color:var(--forest2)}
.tot{display:flex;justify-content:space-between;align-items:baseline;margin-top:26px;padding-top:22px;border-top:2px dashed #cfc7b8;opacity:0}
.tot .l{font-size:26px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#6F6B65}
.tot .v{font-size:64px;font-weight:700;color:var(--forest);letter-spacing:-1px}
.tot .v small{font-size:28px}
.fn{font-size:19px;color:#6F6B65;margin-top:8px;opacity:0}
#end{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#1C5A40 0%,#123A2A 45%,#0B100E 90%);display:none;z-index:30}
#end img{position:absolute;left:50%;top:470px;width:300px;margin-left:-150px}
#end .h{position:absolute;left:0;right:0;top:640px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:96px;line-height:1}
#end .s{position:absolute;left:0;right:0;top:860px;text-align:center;font-size:30px;line-height:1.5;color:#E9E3DA}
#end .u{position:absolute;left:120px;right:120px;top:1020px;text-align:center;font-size:44px;font-weight:700;padding:24px 0;border-radius:70px;background:var(--ivory);color:var(--night)}
#end .f{position:absolute;left:0;right:0;top:1170px;text-align:center;font-size:24px;letter-spacing:3px;color:var(--sage)}
#grain{position:absolute;inset:-200px;background:url(../assets/grain.png);background-size:540px 960px;opacity:.06;mix-blend-mode:overlay;z-index:50;pointer-events:none}
"""

JS = r"""
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3);
const ease=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=x=>{x=cl(x);const c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.5,dist=36){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;el.style.filter=`blur(${(1-k)*6}px)`;return k}
window.TOTAL=TOTAL;
window.setT=function(t){
  $('#grain').style.transform=`translate(${(Math.floor(t*24)*37)%200-100}px,${(Math.floor(t*24)*53)%200-100}px)`;
  // fotografii: cross-fade
  const PH=$$('.ph i'); const W=[0,...ST,T_R];  // 0: perete gol; 1..3 ingrediente; 4: rezultat
  PH.forEach((p,i)=>{const a=PT[i], b=i<PT.length-1?PT[i+1]:99; const fi=i==0?1:out(seg(t,a-.35,a+.45)); const fo=1-seg(t,b-.35,b+.45)*(i<PT.length-1?1:0);
    p.style.opacity=fi*fo; p.style.transform=`scale(${1.12-.08*seg(t,a-.35,Math.min(b,a+6)+.45)})`;});
  // replici
  $$('.line').forEach((l,i)=>{const a=W[i], b=i<W.length-1?W[i+1]:T_T; up(l,t,a+.3,.6,30); l.style.opacity=+l.style.opacity*(1-seg(t,b-.4,b));});
  $$('.big').forEach((g,i)=>{const a=ST[i]; const k=out(seg(t,a+.1,a+.6)); g.style.opacity=k*(1-seg(t,a+T_ING-.4,a+T_ING)); g.style.transform=`translateX(${(1-k)*60}px)`;});
  // fișa
  up($('.card'),t,.5,.6,80);
  $$('.row').forEach((r,i)=>{const a=ST[i]; const k=seg(t,a+.9,a+1.4); r.style.opacity=.25+.75*out(k); r.classList.toggle('on',t>=a+1.6);
    r.querySelector('.chk').textContent=t>=a+1.6?'✓':''; r.style.transform=`scale(${1+.04*Math.sin(Math.PI*seg(t,a+.9,a+1.6))})`;});
  // total
  const tk=up($('.tot'),t,T_T+.1,.6,20); const v=TOTAL_LEI*out(seg(t,T_T+.1,T_T+1.4));
  $('#tv').textContent=v.toLocaleString('ro-RO',{minimumFractionDigits:2,maximumFractionDigits:2});
  up($('.fn'),t,T_T+1.2,.5,10);
  $('#ctitle').textContent = t>=T_R? 'Gata: perete complet.' : 'Rețeta unui perete complet';
  // final
  const E=$('#end'); E.style.display=t>=T_E-.3?'block':'none'; E.style.opacity=out(seg(t,T_E-.3,T_E+.3));
  up($('#end img'),t,T_E+.1,.5,20); up($('#end .h'),t,T_E+.3,.6,30); up($('#end .s'),t,T_E+.8,.5,20); up($('#end .u'),t,T_E+1.3,.5,20); up($('#end .f'),t,T_E+1.8,.5,10);
};
"""


def page(foot):
    photos, pt = [("cx-flatlay.jpg", "50% 45%")], [0]
    for k, i in enumerate(ING):
        photos += [DET[k], (i[6], i[7])]
        pt += [STARTS[k], STARTS[k] + 2.4]
    for k, r in enumerate(RES):
        photos.append(r)
        pt.append(round(T_R + k * T_RES / len(RES), 2))
    lines = ["Trei ingrediente.<br>Un perete complet."] + [i[8] for i in ING] + ["Aceeași rețetă.<br>Orice cameră."]
    rows = "".join(f'<div class="row"><div class="chk"></div><div class="im" style="background-image:url({A}{i[5]})"></div>'
                   f'<div><div class="n">{i[1]}</div><div class="d">{i[2]}</div></div>'
                   f'<div class="q"><b>{i[3]} × {lei(i[4])}</b><span>lei / buc. · {lei(i[3] * i[4])} lei</span></div></div>' for i in ING)
    return f"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Inter:wght@500;600;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="ph">{''.join(f'<i style="background-image:url({A}{p});background-position:{pos}"></i>' for p, pos in photos)}</div>
<img class="logo" src="{A}nmc-logo-alb.png"><div class="tagR">PERETE DE 4 M</div>
{''.join(f'<div class="line" style="opacity:0">{l}</div>' for l in lines)}
{''.join(f'<div class="big" style="opacity:0">{i[0]}</div>' for i in ING)}
<div class="card" style="opacity:0"><h3 id="ctitle">Rețeta unui perete complet</h3><div class="sub">Ingrediente · prețuri nmcromania.ro</div>
{rows}
<div class="tot"><div class="l">Total perete</div><div class="v"><span id="tv">0,00</span> <small>lei</small></div></div>
<div class="fn">Pentru un perete de 4 m cu 2 chenare de 90 × 150 cm. Fără adeziv și manoperă. Prețuri cu TVA.</div></div>
<div id="end"><img src="{A}nmc-logo-alb.png"><div class="h">Perete complet.<br>Din stoc.</div>
<div class="s">Plinte · brâuri · cornișe<br>Livrare imediată pentru produsele din stoc</div>
<div class="u">nmcromania.ro</div><div class="f">CONSULTANȚĂ GRATUITĂ 021 319 35 35{(' · ' + foot.upper()) if foot else ''}</div></div>
<div id="grain"></div>
<script>const PT={json.dumps(pt)};const ST={json.dumps(STARTS)};const T_R={T_R};const T_T={T_T};const T_E={T_E};const T_ING={T_ING};const TOTAL={TOTAL};const TOTAL_LEI={TOTAL_LEI};{JS}
setT(0);</script></body></html>"""


for v, foot in VARIANTS.items():
    (ROOT / "reel" / f"nmc-reteta-{v}.html").write_text(page(foot), encoding="utf-8")
print("OK", TOTAL, "s · total perete", lei(TOTAL_LEI), "lei")
