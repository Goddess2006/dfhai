#!/usr/bin/env python3
"""Conținut SEO pentru categoria https://decoflair.ro/dolce-gabbana (OpenCart 3 / Journal 3).

Rezultate (în out/):
  descriere-categorie.html  → se lipește în Catalog › Categorii › Dolce & Gabbana › Descriere (mod Cod sursă)
  schema-faq.json           → date structurate FAQPage (opțional, în Header/Custom Code doar pe această categorie)
  previzualizare.html       → cum arată textul, local
Rulare: python3 decoflair-seo-dolce-gabbana/build.py
"""
import json
from html import escape as e
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
SITE = "https://decoflair.ro/"

META = {
    "h1": "Tapet Dolce & Gabbana",
    "title": "Tapet Dolce & Gabbana – Panouri de Lux | Deco&Flair",
    "description": "Tapet Dolce & Gabbana pentru living, dormitor și spații de lux: panouri 3 × 3 m, motive baroce și florale, suport textil lavabil. Consultanță gratuită.",
    "keywords": "tapet dolce gabbana, tapet dolce & gabbana, tapet de lux, tapet designer, tapet baroc, tapet floral, panou tapet 3x3, tapet living, tapet dormitor",
    "slug": "dolce-gabbana",
}

FAQ = [
    ("Ce dimensiune are un panou de tapet Dolce & Gabbana?",
     "Majoritatea modelelor din colecție sunt panouri de 300 × 300 cm, adică 9 m² dintr-o singură bucată, pe suport textil Teletta. Colecția include și modele pe rolă de 1,06 × 10,05 m (10,65 m²), pe suport vinil. Dimensiunea exactă apare pe pagina fiecărui model."),
    ("Câte panouri îmi trebuie pentru un perete?",
     "Un panou de 3 × 3 m acoperă un perete de până la 3 m lățime și 3 m înălțime, fără îmbinări vizibile. Pentru pereți mai mari sau pentru modele cu raport de repetiție, consultanții Deco&Flair calculează gratuit necesarul pe baza dimensiunilor camerei."),
    ("Tapetul Dolce & Gabbana se poate curăța?",
     "Da. Modelele pe suport textil sunt super-lavabile: se curăță cu o perie moale, apă și un detergent delicat. Recomandăm să testezi întâi o zonă discretă."),
    ("Modelele sunt în stoc?",
     "Tapetul Dolce & Gabbana se livrează la comandă, pentru fiecare proiect. Disponibilitatea și termenul se confirmă pe pagina produsului și de către un consultant, înainte de plasarea comenzii."),
    ("Se potrivește tapetul Dolce & Gabbana într-un apartament?",
     "Da, cu condiția să îl folosești pe un singur perete-vedetă: în spatele patului, al canapelei sau al mesei. Restul camerei rămâne neutru, iar peretele devine piesa centrală."),
    ("Cu ce combin un perete cu tapet Dolce & Gabbana?",
     "Cu o cornișă elegantă la tavan, cu lumină indirectă LED care scoate în evidență textura și cu culori calme pe ceilalți pereți. Rama perfectă a unui tapet statement sunt profilele decorative albe sau vopsite ton-pe-ton."),
]

LINK = lambda slug, text: f'<a href="{SITE}{slug}">{text}</a>'

BODY = f"""
<p><strong>Tapetul Dolce &amp; Gabbana</strong> aduce pe perete limbajul casei de modă italiene: barocul sicilian, florile opulente, motivele mediteraneene și culorile pline de viață. Nu este un simplu fundal, ci <em>o piesă de haute couture pentru casa ta</em>, aleasă pentru camerele în care vrei ca prima impresie să rămână în minte.</p>
<p>La Deco&amp;Flair selectăm colecțiile de tapet ca niște curatori: pentru calitatea tehnică, pentru capacitatea de a transforma un spațiu și pentru acel factor „wow” pe care îl simți când intri în cameră. Colecția Dolce &amp; Gabbana este, probabil, cel mai îndrăzneț capitol al selecției noastre de {LINK("tapet-premium-design-interior", "tapet premium")}. Ca <strong>dealer autorizat NMC</strong>, Deco&amp;Flair îți aduce modele originale, cu fișă tehnică și suport de specialitate, de la alegere până la montaj.</p>

<h2>De ce să alegi un tapet Dolce &amp; Gabbana</h2>
<ul>
<li><strong>Panouri mari, fără îmbinări.</strong> Majoritatea modelelor sunt panouri de 300 × 300 cm: un perete întreg dintr-o singură bucată, ca o pictură murală.</li>
<li><strong>Suport textil Teletta, super-lavabil.</strong> Aspect catifelat, mat, și întreținere simplă: perie moale, apă și detergent delicat.</li>
<li><strong>Design de autor.</strong> Motive baroce, florale și geometrice inspirate direct din colecțiile de modă ale brandului.</li>
<li><strong>Un singur perete, efect maxim.</strong> Nu ai nevoie să tapetezi toată camera: peretele-vedetă face toată diferența.</li>
</ul>

<h2>Unde arată cel mai bine</h2>
<h3>Living: peretele din spatele canapelei</h3>
<p>Locul firesc pentru un panou statement. Restul pereților rămân în tonuri calde, neutre (crem, nisip, gri cald), iar tapetul devine opera centrală a camerei.</p>
<h3>Dormitor: în locul tăbliei de pat</h3>
<p>Un panou Dolce &amp; Gabbana în spatele patului funcționează ca o tăblie supradimensionată. Creează intimitate și dă dormitorului atmosfera unui apartament de hotel boutique.</p>
<h3>Dining și hol de intrare</h3>
<p>În dining, tapetul pune în scenă masa; în hol, este primul lucru pe care îl văd musafirii. În ambele cazuri, o singură suprafață bine aleasă transformă un spațiu de trecere într-unul memorabil.</p>
<h3>Spații comerciale și HoReCa</h3>
<p>Restaurante, lounge-uri, saloane, recepții și showroom-uri: un perete Dolce &amp; Gabbana comunică imediat poziționarea premium a afacerii.</p>

<h2>Cum îl pui în valoare: sfaturile designerilor Deco&amp;Flair</h2>
<ol>
<li><strong>Încadrează-l.</strong> O {LINK("cornisa-decorativa-interior", "cornișă decorativă")} la tavan și o plintă înaltă „închid” peretele ca pe un tablou.</li>
<li><strong>Adaugă lumină indirectă.</strong> O scafă sau un {LINK("profil-banda-led", "profil pentru bandă LED")} deasupra peretelui scoate în evidență culorile și textura, mai ales seara.</li>
<li><strong>Lasă restul camerei să respire.</strong> Pe ceilalți pereți folosește o culoare extrasă din tapet, într-o nuanță mai stinsă, sau {LINK("chenare-decorative-perete", "chenare decorative")} vopsite ton-pe-ton.</li>
<li><strong>Repetă o culoare.</strong> Preia un ton din model în textile (perne, draperii, covor): camera va părea gândită de un designer.</li>
<li><strong>Tavanul contează.</strong> O {LINK("rozete-decorative-tavan", "rozetă decorativă")} deasupra corpului de iluminat completează stilul baroc al colecției.</li>
</ol>

<h2>Comandă și montaj</h2>
<p>Tapetul Dolce &amp; Gabbana se livrează la comandă, pentru fiecare proiect în parte. Înainte de comandă, îți recomandăm o {LINK("consultanta-premium", "consultanță premium")} gratuită: verificăm dimensiunile peretelui, alegem modelul potrivit și confirmăm termenul de livrare. Dacă vrei să vezi rezultatul înainte de montaj, echipa noastră îți poate pregăti o {LINK("randare-3d", "randare 3D")} a camerei.</p>
<p>Pentru montaj, folosește un {LINK("adeziv-pentru-tapet", "adeziv pentru tapet")} potrivit suportului textil și lucrează pe un perete curat, uscat și uniform. Recomandăm montajul de către un specialist în tapet de lux.</p>
<p>Explorează și celelalte colecții de designer din selecția noastră: {LINK("tapet-roberto-cavalli", "tapet Roberto Cavalli")} și {LINK("tapet-carrara-best", "tapet Carrara Best")} cu efect de marmură.</p>

<h2>Întrebări frecvente despre tapetul Dolce &amp; Gabbana</h2>
{''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in FAQ)}

<p><strong>Ai un proiect în minte?</strong> Sună la <a href="tel:+40723300603">0723 300 603</a> (luni–vineri, 07:30–16:00) sau scrie-ne la <a href="mailto:office@decoflair.ro">office@decoflair.ro</a>. Te ajutăm să alegi modelul care transformă camera într-o declarație de stil.</p>
<p><em>Elevate your space. Define your style.</em></p>
"""

CSS = """<style>
.df-cat{max-width:900px;font-family:'Jost',sans-serif;font-size:16px;line-height:1.75;color:#2B2729}
.df-cat h2{font-family:'Jost',sans-serif;font-weight:500;font-size:26px;line-height:1.2;margin:34px 0 12px;color:#141214}
.df-cat h3{font-family:'Jost',sans-serif;font-weight:500;font-size:19px;margin:22px 0 6px;color:#141214}
.df-cat ul,.df-cat ol{padding-left:22px}.df-cat li{margin-bottom:8px}
.df-cat a{color:#B42127;text-decoration:underline;text-underline-offset:3px}
</style>"""


def main():
    OUT.mkdir(exist_ok=True)
    assert len(META["title"]) <= 60, len(META["title"])
    assert 120 <= len(META["description"]) <= 155, len(META["description"])
    assert "nmcromania" not in BODY and "NMC România" not in BODY and " lei" not in BODY
    frag = CSS + '\n<div class="df-cat">' + BODY + "</div>\n"
    (OUT / "descriere-categorie.html").write_text(frag, encoding="utf-8")
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    (OUT / "schema-faq.json").write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
    prev = f"""<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(META["title"])}</title><meta name="description" content="{e(META["description"])}">
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script></head>
<body style="margin:0;background:#fff"><div style="max-width:960px;margin:30px auto;padding:0 20px">
<h1 style="font:500 34px Jost,sans-serif;color:#141214">{e(META["h1"])}</h1>{frag}</div></body></html>"""
    (OUT / "previzualizare.html").write_text(prev, encoding="utf-8")
    words = len(__import__("re").sub("<[^>]+>", " ", BODY).split())
    print("OK", "title", len(META["title"]), "desc", len(META["description"]), "cuvinte", words)


if __name__ == "__main__":
    main()
