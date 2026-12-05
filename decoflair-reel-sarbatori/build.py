"""Reel Deco&Flair — „Sărbători de poveste”. Instagram/Facebook Reels + TikTok, 1080x1920, 18 s.

Pereche cu mini reel-ul NMC „Sărbători liniștite”, dar în tonul Deco&Flair (auriu pe cărbune, dorință, „casa în care
se întorc toți”) și mult mai spectaculos: din întuneric, un vârtej de praf de aur; particulele zboară și se așază
într-un brad de aur într-o sufragerie de lux cu rozetă și cornișe (imagine Codex `decoflair-inspiratie-50` 04).
Steaua se aprinde cu o explozie de lumină, camera se încălzește, cad confetti aurii; apoi mesajul și sigla cu luciu.
Rulare: python3 build.py && node render.cjs
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOTAL = 18.0

HTML = r"""<!doctype html><html lang="ro"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=Inter:wght@300;500&display=block" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--gold:#C2A15E;--gold2:#E2CB94;--char:#141210;--ivory:#F6F0E4}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0B0A09;color:var(--ivory);font-family:Inter,sans-serif;font-weight:300}
#ph{position:absolute;inset:-50px;background:url(../assets/dining-rozeta.jpg) 50% 50%/cover}
#warm{position:absolute;inset:0;background:radial-gradient(ellipse at 74% 48%,rgba(255,196,110,.38),rgba(255,170,80,0) 55%);mix-blend-mode:soft-light;opacity:0}
#shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,10,9,.75) 0%,rgba(11,10,9,.15) 22%,rgba(11,10,9,0) 48%,rgba(11,10,9,.8) 70%,rgba(11,10,9,.97) 100%)}
#night{position:absolute;inset:0;background:#0B0A09}
#flash{position:absolute;inset:0;background:radial-gradient(circle at 850px 440px,rgba(255,240,205,.95),rgba(255,214,150,.35) 22%,rgba(255,200,120,0) 60%);opacity:0;mix-blend-mode:screen}
canvas{position:absolute;left:0;top:0;width:1080px;height:1920px}
.k{position:absolute;left:0;right:0;top:1290px;text-align:center;font-size:24px;letter-spacing:12px;color:var(--gold2);opacity:0}
.h{position:absolute;left:0;right:0;top:1345px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:156px;line-height:.92;opacity:0;text-shadow:0 8px 50px rgba(0,0,0,.7)}
.h em{font-style:italic;font-weight:400;background:linear-gradient(100deg,#B08A45 0%,#F3E2B4 35%,#C9A35A 55%,#FFF1CC 70%,#B8914B 100%);background-size:250% 100%;-webkit-background-clip:text;background-clip:text;color:transparent}
.s{position:absolute;left:0;right:0;top:1670px;text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;font-size:46px;color:#EFE6D6;opacity:0}
#intro{position:absolute;left:0;right:0;top:430px;text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;font-size:64px;color:var(--gold2);opacity:0}
#end{position:absolute;inset:0;opacity:0;display:none;background:radial-gradient(ellipse at 50% 42%,rgba(34,28,20,.78),rgba(11,10,9,.97) 70%)}
#end .lg{position:absolute;left:50%;top:640px;width:560px;height:215px;margin-left:-280px}
#end .lg img{width:100%;height:100%}
#end .lg .sh{position:absolute;inset:0;-webkit-mask:url(../assets/logo-wide.png) center/contain no-repeat;mask:url(../assets/logo-wide.png) center/contain no-repeat;background:linear-gradient(105deg,rgba(255,255,255,0) 40%,rgba(255,250,230,.95) 50%,rgba(255,255,255,0) 60%);background-size:300% 100%;mix-blend-mode:screen}
#end .w{position:absolute;left:0;right:0;top:940px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:74px;line-height:1.08}
#end .w em{font-style:italic;font-weight:400;color:var(--gold2)}
#end .u{position:absolute;left:250px;right:250px;top:1180px;text-align:center;font-size:36px;font-weight:500;letter-spacing:4px;padding:22px 0;border:1.5px solid var(--gold);border-radius:60px;color:var(--gold2)}
#end .f{position:absolute;left:0;right:0;top:1310px;text-align:center;font-size:22px;letter-spacing:7px;color:#A99A80}
#grain{position:absolute;inset:-200px;background:url(../assets/grain.png);background-size:540px 960px;opacity:.06;mix-blend-mode:overlay;pointer-events:none}
</style></head><body>
<div id="ph"></div><div id="warm"></div><div id="shade"></div><div id="night"></div>
<canvas id="c" width="1080" height="1920"></canvas><div id="flash"></div>
<div id="intro">În seara asta…</div>
<div class="k">DECO&amp;FLAIR VĂ UREAZĂ</div>
<div class="h">Sărbători<br><em>de poveste.</em></div>
<div class="s">În casa în care se întorc toți.</div>
<div id="end"><div class="lg"><img src="../assets/logo-wide.png"><div class="sh"></div></div>
<div class="w">Crăciun fericit<br><em>și un 2027 de poveste.</em></div>
<div class="u">decoflair.ro</div><div class="f">MULȚUMIM CĂ AȚI FOST ALĂTURI DE NOI</div></div>
<div id="grain"></div>
<script>
const TOTAL=__TOTAL__; window.TOTAL=TOTAL;
const $=s=>document.querySelector(s);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out=x=>1-Math.pow(1-cl(x),3);
const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const seg=(t,a,b)=>cl((t-a)/(b-a));
function up(el,t,a,d=.9,dist=26,blur=12){const k=out(seg(t,a,a+d));el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dist}px)`;el.style.filter=`blur(${(1-k)*blur}px)`;return k}
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
const C=$('#c'), g=C.getContext('2d');
// bradul: puncte pe suprafața unui con + în volum
const CX=850, BY=1250, TY=470, R=245, N=2300;
const P=[];
for(let i=0;i<N;i++){
  const u=1-Math.sqrt(rnd(i*3+1)); const a=rnd(i*3+2)*Math.PI*2; const shell=.82+.18*rnd(i*3+3);
  const r=(1-u)*R*shell; const z=Math.cos(a);
  const tx=CX+r*Math.sin(a), ty=BY-u*(BY-TY)+r*z*.14;
  // start: vârtej în centrul ecranului
  const sa=rnd(i+7)*Math.PI*2, sr=80+rnd(i+11)*420;
  P.push({tx,ty,z,u,sa,sr,d:.35+.65*rnd(i+13),big:rnd(i+17)>.93,hue:rnd(i+19)});
}
function dot(x,y,rad,al,warm){const gr=g.createRadialGradient(x,y,0,x,y,rad);
  gr.addColorStop(0,`rgba(255,250,232,${al})`);gr.addColorStop(.3,warm?`rgba(246,205,128,${al*.75})`:`rgba(232,200,150,${al*.6})`);gr.addColorStop(1,'rgba(220,170,90,0)');
  g.fillStyle=gr;g.beginPath();g.arc(x,y,rad,0,Math.PI*2);g.fill();}
function pos(p,t){
  // vârtej 0.6–3.2s, zbor spre brad 2.6–7.4s (eșalonat de jos în sus)
  const spin=t*1.4+p.sa; const vx=540+Math.cos(spin)*p.sr*(1+.15*Math.sin(t+p.sa)), vy=900+Math.sin(spin)*p.sr*.55;
  const a=2.6+p.u*2.6+p.d*.8, k=io(seg(t,a,a+1.6));
  return [vx+(p.tx-vx)*k, vy+(p.ty-vy)*k, k];
}
window.setT=function(t){
  $('#grain').style.transform=`translate(${(Math.floor(t*24)*37)%200-100}px,${(Math.floor(t*24)*53)%200-100}px)`;
  // camera apare pe măsură ce bradul se formează; după stea se încălzește
  const room=io(seg(t,3.0,7.0)), star=seg(t,7.6,7.9);
  $('#night').style.opacity=1-room*.96;
  $('#ph').style.transform=`scale(${1.14-.09*io(seg(t,2.5,TOTAL))})`;
  $('#ph').style.filter=`brightness(${.38+.2*room+.14*out(seg(t,7.6,9.2))}) saturate(${.9+.15*out(seg(t,7.6,9.2))}) sepia(.18)`;
  $('#warm').style.opacity=out(seg(t,7.6,9.4));
  $('#flash').style.opacity=out(star)*(1-seg(t,7.9,9.6));
  up($('#intro'),t,.8,1.0,0,14); $('#intro').style.opacity=+$('#intro').style.opacity*(1-seg(t,2.6,3.4));
  // particule
  g.clearRect(0,0,1080,1920); g.globalCompositeOperation='lighter';
  const vis=seg(t,.3,1.4);
  const hal=out(seg(t,4,7.4))*(.92+.08*Math.sin(t*1.6));
  if(hal>0){g.save();g.filter='blur(50px)';const gr=g.createLinearGradient(0,TY,0,BY);gr.addColorStop(0,`rgba(255,205,120,${.16*hal})`);gr.addColorStop(1,`rgba(240,170,80,${.3*hal})`);
    g.fillStyle=gr;g.beginPath();g.moveTo(CX,TY);g.lineTo(CX+R,BY);g.lineTo(CX-R,BY);g.closePath();g.fill();g.restore();}
  for(let i=0;i<N;i++){const p=P[i]; const [x,y,k]=pos(p,t); const [x0,y0]=pos(p,t-1/30);
    const front=p.z>0; const settled=k>.98;
    const tw=settled? .55+.45*Math.sin(t*(2.2+p.hue*3)+p.sa*5):1;
    const al=vis*(settled?(front?1:.45):.8)*tw*(.6+.4*p.d);
    // dâră în zbor
    if(k>0&&k<.98){g.strokeStyle=`rgba(240,205,140,${al*.5})`;g.lineWidth=1.4;g.beginPath();g.moveTo(x0,y0);g.lineTo(x,y);g.stroke();}
    dot(x,y,(p.big?(front?20:12):(front?9:6))*(settled?1:.8),al,p.hue>.4);
  }
  // steaua
  const sk=out(seg(t,7.5,8.1));
  if(sk>0){const x=CX,y=TY-34; const pul=1+.05*Math.sin(t*2.4);
    dot(x,y,220*sk*pul,.28*sk,true); dot(x,y,60*pul,.95*sk,true);
    g.strokeStyle=`rgba(255,244,215,${.9*sk})`;
    for(let j=0;j<8;j++){const a=j*Math.PI/4+.0, L=(j%2?55:115)*sk*pul; g.lineWidth=j%2?1.2:2.4; g.beginPath(); g.moveTo(x,y); g.lineTo(x+Math.cos(a)*L,y+Math.sin(a)*L); g.stroke();}
    // dâră anamorfică
    const gr=g.createLinearGradient(x-520,y,x+520,y); gr.addColorStop(0,'rgba(255,220,160,0)'); gr.addColorStop(.5,`rgba(255,236,200,${.55*sk*(1-.6*seg(t,8.2,10))})`); gr.addColorStop(1,'rgba(255,220,160,0)');
    g.fillStyle=gr; g.fillRect(x-520,y-3,1040,6);}
  // confetti de aur după stea
  if(t>7.6){for(let i=0;i<160;i++){const ts=t-7.6, sp=380+rnd(i+41)*620, a=rnd(i+43)*Math.PI*2;
      const x=CX+Math.cos(a)*sp*ts*.9, y=TY-34+Math.sin(a)*sp*ts*.9+260*ts*ts;
      const al=(1-seg(ts,1.2,3.2))*(.5+.5*Math.sin(ts*12+i)); if(al<=0||y>1920)continue;
      dot(x,y,3+rnd(i+47)*5,al,true);}}
  // praf de aur care plutește
  for(let i=0;i<80;i++){const sp=25+rnd(i)*45; const x0=rnd(i+1)*1080; const y=((rnd(i+2)*1920+t*sp)%1920);
    dot(x0+Math.sin(t*.6+i)*14,y,2.5+rnd(i+3)*4,.28*(.5+.5*Math.sin(t*1.3+i))*seg(t,3,6),true);}
  g.globalCompositeOperation='source-over';
  // text
  up($('.k'),t,9.0,.8,12,6); up($('.h'),t,9.4,1.2,34,18); up($('.s'),t,10.8,.9,16,8);
  $('.h em').style.backgroundPosition=`${100-100*seg(t,9.8,12.5)}% 0`;
  for(const s of ['.k','.h','.s']){const e=$(s); e.style.opacity=+e.style.opacity*(1-seg(t,13.0,13.6));}
  // final
  const E=$('#end'); E.style.display=t>=13.0?'block':'none'; E.style.opacity=out(seg(t,13.0,13.8));
  up($('#end .lg'),t,13.4,1.0,18,14); $('#end .sh').style.backgroundPosition=`${100-100*io(seg(t,14.3,15.6))}% 0`;
  up($('#end .w'),t,14.4,1.0,22,12); up($('#end .u'),t,15.3,.8,14,6); up($('#end .f'),t,15.9,.8,10,4);
};
setT(0);
</script></body></html>"""

(ROOT / "reel" / "sarbatori.html").write_text(HTML.replace("__TOTAL__", str(TOTAL)), encoding="utf-8")
print("OK", TOTAL, "s")
