"""Mini reel NMC România — „Sărbători liniștite”. Instagram/Facebook Reels + TikTok, 1080x1920, 13 s.

Living de lux, seara (scafă LED, ferestre spre oraș; imagine Codex `decoflair-inspiratie-50` 07).
Camera se aprinde din întuneric, apoi în fața ferestrei se desenează un brad din lumină (spirală de luminițe aurii),
steaua se aprinde, apare mesajul. Fără preț, fără ofertă: doar urarea.
Rulare: python3 build.py && node render.cjs
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOTAL = 13.0

HTML = r"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;1,400&family=Inter:wght@300;500&display=block" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--ivory:#F2ECE3;--gold:#E9C987;--forest:#123A2A;--night:#070A09}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--night);color:var(--ivory);font-family:Inter,sans-serif;font-weight:300}
#ph{position:absolute;inset:-40px;background:url(../assets/living-seara.jpg) 20% 50%/cover}
#shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,10,9,.55) 0%,rgba(7,10,9,0) 18%,rgba(7,10,9,0) 50%,rgba(7,10,9,.82) 72%,rgba(7,10,9,.97) 100%)}
#night{position:absolute;inset:0;background:var(--night)}
canvas{position:absolute;left:0;top:0;width:1080px;height:1920px}
#glow{position:absolute;inset:0;background:radial-gradient(circle at 300px 950px,rgba(233,190,110,.34),rgba(233,190,110,0) 460px);mix-blend-mode:screen;opacity:0}
.logo{position:absolute;left:50%;top:120px;height:44px;margin-left:-62px;opacity:0}
.k{position:absolute;left:0;right:0;top:1330px;text-align:center;font-size:24px;letter-spacing:12px;color:var(--gold);opacity:0}
.h{position:absolute;left:0;right:0;top:1385px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:150px;line-height:.95;opacity:0;text-shadow:0 6px 40px rgba(0,0,0,.6)}
.h em{font-style:italic;font-weight:400;color:#F3DFB4}
.s{position:absolute;left:0;right:0;top:1700px;text-align:center;font-size:30px;letter-spacing:2px;color:#E6DED2;opacity:0}
.u{position:absolute;left:0;right:0;top:1780px;text-align:center;font-size:26px;letter-spacing:8px;color:var(--gold);opacity:0}
#grain{position:absolute;inset:-200px;background:url(../assets/grain.png);background-size:540px 960px;opacity:.06;mix-blend-mode:overlay;pointer-events:none}
</style></head><body>
<div id="ph"></div><div id="shade"></div><div id="glow"></div><canvas id="c" width="1080" height="1920"></canvas><div id="night"></div>
<img class="logo" src="../assets/nmc-logo-alb.png">
<div class="k">NMC ROMÂNIA VĂ UREAZĂ</div>
<div class="h">Sărbători<br><em>liniștite.</em></div>
<div class="s">Lumină caldă. Oameni dragi. Acasă.</div>
<div class="u">NMCROMANIA.RO</div>
<div id="grain"></div>
<script>
const TOTAL=__TOTAL__; window.TOTAL=TOTAL;
const $=s=>document.querySelector(s);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3);
const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.9,dist=26,blur=10){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;el.style.filter=`blur(${(1-k)*blur}px)`;return k}
// pseudo-random determinist
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
const C=$('#c'), g=C.getContext('2d');
const CX=300, BY=1250, TY=500, R=205, TURNS=11, N=1400;
function pt(u,ph=0){const a=u*TURNS*Math.PI*2+ph, r=(1-u)*R*(0.15+0.85*Math.pow(1-u,0.15)); return [CX+r*Math.sin(a), BY-u*(BY-TY)+r*Math.cos(a)*0.16, Math.cos(a)];}
function bulb(x,y,rad,al){const gr=g.createRadialGradient(x,y,0,x,y,rad);gr.addColorStop(0,`rgba(255,246,222,${al})`);gr.addColorStop(.25,`rgba(250,214,140,${al*.7})`);gr.addColorStop(1,'rgba(240,180,90,0)');g.fillStyle=gr;g.beginPath();g.arc(x,y,rad,0,Math.PI*2);g.fill();}
window.setT=function(t){
  $('#grain').style.transform=`translate(${(Math.floor(t*24)*37)%200-100}px,${(Math.floor(t*24)*53)%200-100}px)`;
  // camera se aprinde
  $('#night').style.opacity=1-io(seg(t,.2,2.4))*.97;
  $('#ph').style.transform=`scale(${1.1-.07*seg(t,0,TOTAL)}) translateX(${-14*seg(t,0,TOTAL)}px)`;
  $('#ph').style.filter=`brightness(${.8+.25*io(seg(t,.2,2.4))}) saturate(.95)`;
  // bradul din lumină
  g.clearRect(0,0,1080,1920);
  const p=io(seg(t,1.6,6.0)); const n=Math.floor(N*p);
  g.globalCompositeOperation='lighter';
  // silueta caldă a bradului (con difuz)
  const sil=out(seg(t,2.4,6.4));
  if(sil>0){const top=BY-(BY-TY)*p; g.save(); g.filter='blur(38px)'; const gr=g.createLinearGradient(0,TY,0,BY);
    gr.addColorStop(0,`rgba(250,210,140,${.10*sil})`); gr.addColorStop(1,`rgba(230,170,90,${.20*sil})`); g.fillStyle=gr;
    g.beginPath(); g.moveTo(CX,top); g.lineTo(CX+R*.95*(1-(top-TY)/(BY-TY))+R*.0,BY); g.lineTo(CX-R*.95,BY); g.closePath(); g.fill(); g.restore();}
  for(const ph of [0,Math.PI]){
  for(const front of [false,true]){
    g.lineWidth=front?2.2:1.2; g.lineCap='round';
    g.shadowColor='rgba(245,200,120,.9)'; g.shadowBlur=front?14:6;
    g.beginPath(); let on=false;
    for(let i=0;i<=n;i++){const [x,y,z]=pt(i/N,ph); const f=z>-0.05; if(f===front){ if(!on){g.moveTo(x,y);on=true;} else g.lineTo(x,y);} else on=false;}
    g.strokeStyle=front?`rgba(250,222,165,${ph?.45:.75})`:'rgba(220,180,120,.22)'; g.stroke();
  }}
  g.shadowBlur=0;
  // becuri
  for(let j=0;j<2*n;j+=5){const i=j>>1, ph=(j&1)?Math.PI:0; const [x,y,z]=pt(i/N,ph); const age=seg(t,1.6+6*0+ (i/N)*4.4, 1.6+(i/N)*4.4+.5);
    const tw=.55+.45*Math.sin(t*(2+rnd(j)*3)+rnd(j+9)*6); const front=z>0;
    bulb(x,y,(front?13:8)*(.6+.4*age),(front?.9:.32)*tw*out(age));}
  // vârful și steaua
  const st=out(seg(t,5.6,6.4));
  if(st>0){const x=CX,y=TY-26; bulb(x,y,120*st,.35*st); bulb(x,y,34,.95*st);
    g.strokeStyle=`rgba(255,240,205,${.9*st})`; g.lineWidth=2;
    const L=70*st*(1+.06*Math.sin(t*2.2));
    for(const a of [0,Math.PI/2]){g.beginPath();g.moveTo(x-L*Math.cos(a),y-L*Math.sin(a));g.lineTo(x+L*Math.cos(a),y+L*Math.sin(a));g.stroke();}
    g.lineWidth=1.2; const l2=L*.45; for(const a of [Math.PI/4,3*Math.PI/4]){g.beginPath();g.moveTo(x-l2*Math.cos(a),y-l2*Math.sin(a));g.lineTo(x+l2*Math.cos(a),y+l2*Math.sin(a));g.stroke();}}
  // praf de aur care coboară
  for(let i=0;i<70;i++){const sp=30+rnd(i)*50; const x0=40+rnd(i+1)*1000; const y=((rnd(i+2)*1920+t*sp)%1920);
    const a=.25*(.5+.5*Math.sin(t*1.5+i))*seg(t,2,4); bulb(x0+Math.sin(t*.7+i)*12,y,3+rnd(i+3)*5,a);}
  g.globalCompositeOperation='source-over';
  $('#glow').style.opacity=.9*out(seg(t,2,6.4))*(.9+.1*Math.sin(t*1.7));
  // text
  up($('.k'),t,6.6,.8,12,6); up($('.h'),t,7.0,1.2,30,16); up($('.s'),t,8.4,.8,14,6);
  up($('.logo'),t,9.6,.8,10,6); up($('.u'),t,10.0,.8,10,6);
};
setT(0);
</script></body></html>"""

(ROOT / "reel" / "sarbatori.html").write_text(HTML.replace("__TOTAL__", str(TOTAL)), encoding="utf-8")
print("OK", TOTAL, "s")
