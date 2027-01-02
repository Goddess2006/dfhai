const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const D=__dirname;
const css=`@font-face{font-family:R;font-weight:400;src:url("../decoflairhub-catalog-produse/fonturi/Roboto-Regular.ttf")}@font-face{font-family:R;font-weight:500;src:url("../decoflairhub-catalog-produse/fonturi/Roboto-Medium.ttf")}
*{margin:0;box-sizing:border-box}body{font-family:R;overflow:hidden}`;
const A='../decoflairhub-catalog-produse/assets/';
const H={
'facebook-profil-decoflair-hub':[1080,1080,1,`<div style="width:1080px;height:1080px;background:#3a2c28;display:flex;align-items:center;justify-content:center"><img src="${A}simbol-deschis.svg" style="width:640px;margin-left:-6px"></div>`],
'facebook-coperta-decoflair-hub':[1702,630,1,`<style>.f{position:absolute;top:0;height:630px;width:531px;background-size:cover}</style>
<div style="position:relative;width:1702px;height:630px;background:#faf7f2">
<div class="f" style="left:0;background-image:url(../decoflair-lux-2027/assets/amb-led.jpg);background-size:auto 790px;background-position:-255px -20px"></div>
<div class="f" style="right:0;background-image:url(../decoflair-home-exterior/profile-exterior-modern-clasic-870x1180.jpg);background-size:600px auto;background-position:-52px -70px"></div>
<div style="position:absolute;left:531px;width:640px;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#24221f">
<div style="display:flex;align-items:center;gap:16px"><img src="${A}simbol.svg" style="width:66px"><div style="text-align:left"><div style="font-size:42px;letter-spacing:-.045em;line-height:1">Deco<span style="color:#a8743f">&amp;</span>Flair</div><div style="font-size:13px;font-weight:500;letter-spacing:.22em;margin-top:5px">HUB</div></div></div>
<div style="font-size:92px;line-height:1.02;letter-spacing:-.045em;margin:44px 0 36px">Casa ta,<br>în relief.</div>
<div style="font-size:28px;line-height:1.4;color:#55504a">Profile decorative<br>pentru interior și fațadă</div></div></div>`]};
(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(H).map(async([n,[w,h,s,x]])=>{const t=path.join(D,`_${n}.html`);fs.writeFileSync(t,`<!doctype html><meta charset=utf-8><style>${css}</style>${x}`);const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:n.includes('coperta')?2:1});await p.goto('file://'+t);await p.evaluate(()=>document.fonts.ready);console.log(n,await p.evaluate(()=>document.fonts.check('40px R')));await p.screenshot({path:path.join(D,n+'.png')});fs.unlinkSync(t)}));await b.close()})()
