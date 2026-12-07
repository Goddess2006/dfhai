"""Postări NMC România, săptămâna 7–11 decembrie 2026: Facebook + Instagram, axate pe vânzare.
În fiecare zi un produs: imagine de ambient (biblioteca Codex) + card cu produsul + preț verificat pe nmcromania.ro (07.12.2026, cu TVA).
Stil NMC: luminos, ivoriu + verde pădure, Inter; fără auriu, fără fundal închis (acelea sunt ale Deco&Flair).
Formate: feed 4:5 (1080x1350) și story 9:16 (1080x1920) pentru fiecare zi.
Rulare: python3 build.py && node render.cjs  → out/*.jpg
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)
A = "../../nmc-video-interior/assets/"

# zi, slug, ambient, poziție, imagine produs, kicker, titlu (hook), specificații, preț, unitate, url
DAYS = [
    ("Luni 07.12", "1-luni-cornisa-led-il18", "cx-scafa.jpg", "50% 35%", "p-il18.jpg",
     "Cornișă LED · IL18", "Lumina care nu se vede.<br><b>Doar se simte.</b>", "121 × 90 mm · bară de 2 m · pentru bandă LED",
     "217,55", "lei / bară", "https://www.nmcromania.ro/cornisa-led-il18-121x90x2000"),
    ("Marți 08.12", "2-marti-riflaj-stejar", "jp-lemn1.jpg", "50% 45%", "p-riflaj.jpg",
     "Riflaj acustic 3D · stejar deschis", "Căldura lemnului.<br><b>Liniștea din cameră.</b>", "panou 565 × 2600 mm · fonoabsorbant",
     "382,54", "lei / panou", "https://www.nmcromania.ro/riflaj-acustic-panou-3d-stejar-deschis"),
    ("Miercuri 09.12", "3-miercuri-chenare-wo2", "cx-living.jpg", "50% 30%", "p-wo2.jpg",
     "Brâu decorativ · WO2", "Un perete gol.<br><b>Patru chenare mai târziu.</b>", "38 × 18 mm · bară de 2 m · polimer dur, se vopsește",
     "66,03", "lei / bară", "https://www.nmcromania.ro/brau-decorativwo2-wallstyl"),
    ("Joi 10.12", "4-joi-plinta-led-il11", "a-il11.jpg", "50% 55%", "p-il11.jpg",
     "Plintă cu LED · IL11", "Holul care te conduce<br><b>acasă, pe lumină.</b>", "80 × 20 mm · bară de 2 m · pentru bandă LED",
     "210,36", "lei / bară", "https://www.nmcromania.ro/plinta-decorativa-parchet-alba-polimer-dur-wallstyl-il11-80x20x2m"),
    ("Vineri 11.12", "5-vineri-cornisa-wt10", "a2-cornisa.jpg", "50% 20%", "p-wt10.jpg",
     "Cornișă de tavan · WT10", "Privește în sus.<br><b>Acolo începe eleganța.</b>", "84 × 84 mm · bară de 2 m · polimer dur",
     "148,56", "lei / bară", "https://www.nmcromania.ro/cornisa-decorativawt10-wallstyl"),
]

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{position:relative;overflow:hidden;background:#EFE7DB;color:#123A2A;font-family:Inter,sans-serif}
.ph{position:absolute;left:0;top:0;right:0;background-size:cover}
.ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,30,20,.35) 0%,rgba(10,30,20,0) 18%)}
.logo{position:absolute;left:56px;top:52px;height:40px}
.day{position:absolute;right:56px;top:50px;font-size:15px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:#123A2A;background:rgba(239,231,219,.92);border-radius:999px;padding:12px 22px}
.pan{position:absolute;left:0;right:0;bottom:0;background:#EFE7DB;box-shadow:0 -18px 40px rgba(18,58,42,.16)}
.card{position:absolute;background:#fff center/cover no-repeat;border-radius:22px;box-shadow:0 18px 44px rgba(18,58,42,.22);border:8px solid #fff}
.stock{position:absolute;font-size:14px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#1C5A40;background:#DDE8DF;border-radius:999px;padding:9px 16px}
.k{font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:#3F6E55}
.h{font-weight:300;line-height:1.04;letter-spacing:-.025em;color:#123A2A}
.h b{font-weight:600;color:#1C5A40}
.sp{color:#4A5F53;line-height:1.4}
.pr{display:flex;align-items:baseline;gap:12px}
.pr .v{font-weight:600;letter-spacing:-.03em;color:#123A2A}
.pr .u{color:#4A5F53}
.cta{display:inline-flex;align-items:center;gap:14px;background:#1C5A40;color:#F4EEE4;border-radius:999px;font-weight:600;letter-spacing:.06em}
"""
FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=block" rel="stylesheet">'


def page(w, h, body):
    return (f'<!doctype html><html lang="ro"><head><meta charset="utf-8">{FONT}<style>{CSS}'
            f'body{{width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>')


def feed(d):
    day, slug, amb, pos, prod, k, hook, spec, price, unit, url = d
    return page(1080, 1350, f"""
<div class="ph" style="height:880px;background-image:url({A}{amb});background-position:{pos}"></div>
<img class="logo" src="{A}nmc-logo-alb.png">
<div class="pan" style="height:470px"></div>
<div class="card" style="left:56px;top:770px;width:300px;height:300px;background-image:url({A}{prod})"></div>
<div class="stock" style="left:56px;top:1100px">● În stoc</div>
<div style="position:absolute;left:400px;right:56px;top:910px">
 <div class="k" style="font-size:15px">{k}</div>
 <div class="h" style="font-size:50px;margin-top:16px">{hook}</div>
 <div class="sp" style="font-size:19px;margin-top:16px">{spec}</div>
 <div class="pr" style="margin-top:20px"><span class="v" style="font-size:64px">{price}</span><span class="u" style="font-size:20px">{unit} · TVA inclus</span></div>
</div>
<div class="cta" style="position:absolute;left:56px;bottom:52px;font-size:19px;padding:20px 34px">Comandă pe nmcromania.ro →</div>""")


def story(d):
    day, slug, amb, pos, prod, k, hook, spec, price, unit, url = d
    return page(1080, 1920, f"""
<div class="ph" style="height:1200px;background-image:url({A}{amb});background-position:{pos}"></div>
<img class="logo" src="{A}nmc-logo-alb.png" style="top:150px;left:64px;height:44px">
<div class="pan" style="height:760px"></div>
<div class="card" style="left:64px;top:1040px;width:330px;height:330px;background-image:url({A}{prod})"></div>
<div class="stock" style="left:64px;top:1400px">● În stoc</div>
<div style="position:absolute;left:440px;right:64px;top:1200px">
 <div class="k" style="font-size:16px">{k}</div>
 <div class="h" style="font-size:52px;margin-top:16px">{hook}</div>
</div>
<div style="position:absolute;left:64px;right:64px;top:1470px">
 <div class="sp" style="font-size:24px">{spec}</div>
 <div class="pr" style="margin-top:18px"><span class="v" style="font-size:88px">{price}</span><span class="u" style="font-size:24px">{unit} · TVA inclus</span></div>
</div>
<div class="cta" style="position:absolute;left:50%;transform:translateX(-50%);bottom:150px;font-size:22px;padding:24px 42px">Atinge linkul și comandă →</div>""")


for d in DAYS:
    (OUT / f"{d[1]}-feed-1080x1350.html").write_text(feed(d), encoding="utf-8")
    (OUT / f"{d[1]}-story-1080x1920.html").write_text(story(d), encoding="utf-8")
print("OK", len(DAYS) * 2)
