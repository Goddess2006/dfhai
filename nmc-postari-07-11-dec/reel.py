"""Reel NMC România pentru săptămâna 7–11 decembrie 2026: „5 detalii care pregătesc casa de sărbători”. 1080x1920, ~22 s.
Aceleași 5 produse, ambiente și prețuri ca postările (DAYS din build.py, prețuri verificate pe 07.12.2026, cu TVA).
Hook (2,2 s) → 5 scene de câte 3,4 s (ambient care urcă, card de produs, preț care numără) → final cu toate prețurile (3 s).
Stil NMC: ivoriu + verde pădure, Inter. Rulare: python3 reel.py && node render_reel.cjs
"""
from pathlib import Path
import json
from build import DAYS, A, ROOT

HOOK, SC, OUTRO = 2.2, 3.4, 3.2
TOTAL = HOOK + SC * len(DAYS) + OUTRO
NAMES = ["Cornișă LED IL18", "Riflaj acustic 3D", "Brâu WO2 · chenare", "Plintă LED IL11", "Cornișă WT10"]
UNITS = ["lei / bară", "lei / panou", "lei / bară", "lei / bară", "lei / bară"]
data = [dict(amb=d[2], pos=d[3], prod=d[4], k=d[5], hook=d[6], spec=d[7], price=d[8], unit=d[9], name=n) for d, n in zip(DAYS, NAMES)]

scenes = "".join(f"""
<div class="sc" id="s{i}"><div class="ph" style="background-image:url({A}{d['amb']});background-position:{d['pos']}"></div></div>
<div class="card" id="c{i}" style="background-image:url({A}{d['prod']})"></div>
<div class="tx" id="t{i}">
 <div class="num">{i+1:02d} <span>/ 05</span></div>
 <div class="k">{d['k']}</div>
 <div class="h">{d['hook']}</div>
</div>
<div class="tx2" id="u{i}">
 <div class="stock">● În stoc</div>
 <div class="sp">{d['spec']}</div>
 <div class="pr"><span class="v" data-p="{d['price']}">{d['price']}</span><span class="u">{d['unit']} · TVA inclus</span></div>
</div>""" for i, d in enumerate(data))

grid = "".join(f"""<div class="gi" id="g{i}"><div class="gc" style="background-image:url({A}{d['prod']})"></div>
 <div class="gn">{d['name']}</div><div class="gp">{d['price']} <span>{u}</span></div></div>""" for i, (d, u) in enumerate(zip(data, UNITS)))
strip = "".join(f'<div class="st" id="h{i}" style="background-image:url({A}{d["amb"]});background-position:{d["pos"]}"></div>' for i, d in enumerate(data))

HTML = r"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#EFE7DB;color:#123A2A;font-family:Inter,sans-serif}
.sc{position:absolute;left:0;top:0;width:1080px;height:1200px;overflow:hidden;clip-path:inset(100% 0 0 0)}
.ph{position:absolute;inset:0;background-size:cover}
.ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,30,20,.38) 0%,rgba(10,30,20,0) 20%)}
#pan{position:absolute;left:0;right:0;top:1200px;bottom:0;background:#EFE7DB;box-shadow:0 -18px 40px rgba(18,58,42,.16);z-index:20}
.card{position:absolute;left:64px;top:1040px;width:330px;height:330px;background:#fff center/cover no-repeat;border-radius:22px;border:8px solid #fff;box-shadow:0 18px 44px rgba(18,58,42,.22);z-index:30;opacity:0}
.tx{position:absolute;left:440px;right:64px;top:1225px;z-index:30;opacity:0}
.tx2{position:absolute;left:64px;right:64px;top:1405px;z-index:30;opacity:0}
.num{font-size:22px;font-weight:600;letter-spacing:.1em;color:#1C5A40}.num span{color:#8DA596}
.k{font-size:17px;font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:#3F6E55;margin-top:14px}
.h{font-size:50px;font-weight:300;line-height:1.05;letter-spacing:-.025em;margin-top:14px}.h b{font-weight:600;color:#1C5A40}
.stock{display:inline-block;font-size:15px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#1C5A40;background:#DDE8DF;border-radius:999px;padding:9px 16px}
.sp{font-size:25px;color:#4A5F53;margin-top:30px}
.pr{display:flex;align-items:baseline;gap:14px;margin-top:10px}.pr .v{font-size:110px;font-weight:600;letter-spacing:-.035em}.pr .u{font-size:25px;color:#4A5F53}
.logo{position:absolute;height:44px;z-index:40}
.green{filter:brightness(0) saturate(100%) invert(17%) sepia(26%) saturate(1100%) hue-rotate(108deg) brightness(92%)}
#bars{position:absolute;left:64px;right:64px;top:80px;display:flex;gap:10px;z-index:40}
#bars div{flex:1;height:5px;border-radius:3px;background:rgba(255,255,255,.4);overflow:hidden}#bars i{display:block;height:100%;width:0;background:#fff}
#hook,#out{position:absolute;inset:0;z-index:50;background:#EFE7DB}
#hook .t{position:absolute;left:80px;right:80px;top:330px;font-size:108px;font-weight:300;line-height:1.02;letter-spacing:-.035em}
#hook .t b{font-weight:600;color:#1C5A40}
#hook .kk{position:absolute;left:84px;top:260px;font-size:20px;font-weight:600;letter-spacing:.3em;color:#3F6E55}
.strip{position:absolute;left:0;right:0;top:1010px;height:640px}
.st{position:absolute;top:0;width:300px;height:520px;border-radius:24px;background-size:cover;box-shadow:0 20px 50px rgba(18,58,42,.2)}
#out .tt{position:absolute;left:0;right:0;top:250px;text-align:center;font-size:80px;font-weight:300;line-height:1.05;letter-spacing:-.03em}
#out .tt b{font-weight:600;color:#1C5A40}
.grid{position:absolute;left:64px;right:64px;top:520px;display:flex;flex-wrap:wrap;justify-content:center;gap:26px 26px}
.gi{width:300px;opacity:0}
.gc{width:300px;height:300px;border-radius:20px;border:6px solid #fff;background:#fff center/cover;box-shadow:0 14px 34px rgba(18,58,42,.18)}
.gn{font-size:22px;font-weight:500;margin-top:14px}.gp{font-size:40px;font-weight:600;letter-spacing:-.02em;margin-top:4px}.gp span{font-size:18px;font-weight:400;color:#4A5F53}
.cta{position:absolute;left:50%;transform:translateX(-50%);top:1690px;white-space:nowrap;background:#1C5A40;color:#F4EEE4;border-radius:999px;font-size:30px;font-weight:600;letter-spacing:.04em;padding:28px 52px}
.note{position:absolute;left:0;right:0;top:1820px;text-align:center;font-size:19px;color:#4A5F53}
</style></head><body>
__SCENES__
<div id="pan"></div>
<div id="bars">__BARS__</div>
<img class="logo" id="lg" src="__A__nmc-logo-alb.png" style="left:64px;top:118px">
<div id="hook"><img class="logo green" src="__A__nmc-logo-alb.png" style="left:84px;top:140px">
 <div class="kk">GATA DE SĂRBĂTORI</div>
 <div class="t">5 detalii care<br>pregătesc casa<br><b>de sărbători.</b></div>
 <div class="strip">__STRIP__</div></div>
<div id="out"><img class="logo green" src="__A__nmc-logo-alb.png" style="left:50%;top:120px;transform:translateX(-50%)">
 <div class="tt">Alegeți detaliul<br><b>casei dumneavoastră.</b></div>
 <div class="grid">__GRID__</div>
 <div class="cta" id="cta">Comandă pe nmcromania.ro →</div>
 <div class="note" id="note">Prețuri cu TVA · produse în stoc</div></div>
<script>
const TOTAL=__TOTAL__,HOOK=__HOOK__,SC=__SC__,N=5;window.TOTAL=TOTAL;
const $=s=>document.querySelector(s);const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},seg=(t,a,b)=>cl((t-a)/(b-a));
function show(el,k,dx=0,dy=26){el.style.opacity=k;el.style.transform=`translate(${(1-k)*dx}px,${(1-k)*dy}px)`;}
const fmt=v=>{const [a,b]=v.toFixed(2).split('.');return a.replace(/\B(?=(\d{3})+(?!\d))/g,'.')+','+b};
window.setT=function(t){
  // hook
  const ho=1-io(seg(t,HOOK-.35,HOOK+.15));$('#hook').style.opacity=ho;$('#hook').style.display=ho<=0?'none':'block';
  show($('#hook .kk'),out(seg(t,.05,.5)),0,14);show($('#hook .t'),out(seg(t,.15,.8)),0,40);
  for(let i=0;i<N;i++){const k=out(seg(t,.35+i*.12,1.0+i*.12));const el=$('#h'+i);el.style.left=(22+i*189)+'px';
    el.style.transform=`translateY(${(1-k)*260+ (i%2?40:0)}px) rotate(${(i-2)*2.5}deg)`;el.style.opacity=k;}
  // scene
  for(let i=0;i<N;i++){const t0=HOOK+i*SC,u=t-t0,sc=$('#s'+i);
    const w=io(seg(u,-.15,.45));sc.style.clipPath=`inset(${(1-w)*100}% 0 0 0)`;sc.style.zIndex=1+i;
    sc.querySelector('.ph').style.transform=`scale(${1.14-.1*seg(u,-.15,SC+.4)})`;
    const vis=u>-.2&&u<SC+.2, fo=1-seg(u,SC-.3,SC-.05);
    const ck=vis?out(seg(u,.35,.85))*fo:0;const c=$('#c'+i);c.style.opacity=ck;c.style.transform=`translateX(${(1-ck)*-80}px) rotate(${(1-ck)*-4}deg)`;
    show($('#t'+i),vis?out(seg(u,.4,.95))*fo:0,0,30);show($('#u'+i),vis?out(seg(u,.75,1.25))*fo:0,0,24);
    const v=$('#u'+i+' .v'),p=parseFloat(v.dataset.p.replace('.','').replace(',','.'));v.textContent=fmt(p*io(seg(u,.8,1.6)));
    const bar=$('#bars div:nth-child('+(i+1)+') i');bar.style.width=(100*seg(u,0,SC))+'%';}
  const inS=t>HOOK-.2&&t<HOOK+N*SC;$('#bars').style.opacity=inS?1:0;$('#lg').style.opacity=inS?1:0;
  // final
  const t1=HOOK+N*SC-.3,ok=io(seg(t,t1,t1+.5));$('#out').style.opacity=ok;$('#out').style.display=ok<=0?'none':'block';
  show($('#out .tt'),out(seg(t,t1+.2,t1+.8)),0,30);
  for(let i=0;i<N;i++)show($('#g'+i),out(seg(t,t1+.35+i*.1,t1+.9+i*.1)),0,40);
  show($('#cta'),out(seg(t,t1+1.0,t1+1.5)),0,20);$('#cta').style.transform+=' translateX(-50%)';$('#cta').style.left='50%';
  show($('#note'),out(seg(t,t1+1.2,t1+1.7)),0,10);
};
setT(0);
</script></body></html>"""

(ROOT / "reel").mkdir(exist_ok=True)
html = (HTML.replace("__SCENES__", scenes).replace("__GRID__", grid).replace("__STRIP__", strip)
        .replace("__BARS__", "<div><i></i></div>" * len(DAYS)).replace("__A__", A)
        .replace("__TOTAL__", f"{TOTAL:.2f}").replace("__HOOK__", str(HOOK)).replace("__SC__", str(SC)))
(ROOT / "reel" / "reel.html").write_text(html, encoding="utf-8")
print("OK", round(TOTAL, 1), "s")
