#!/usr/bin/env python3
"""Pagina de verificat pentru colegi: propunerea de listare decoflairhub.ro, într-un singur HTML.

Utilizare: python3 decizie-listare/pagina_verificare.py <decizii.json> <decizie.json> <decizie-poze.json> <iesire.html>

Arată regulile, produsele noi, kiturile, listarea pe familii și ce scoatem. Despre vânzări arată doar
locul în familie și ponderea; fără valori în lei, fără costuri sau marje.
"""
import json
import sys
from html import escape
from pathlib import Path

DEC, DATA, PICS, OUT = (Path(a) for a in sys.argv[1:5])
dec = json.loads(DEC.read_text())
rows = {r["n"]: r for r in json.loads(DATA.read_text())["rows"]}
pics = json.loads(PICS.read_text())
CALC = "https://claude.ai/artifact/VrYEqLznCFuHDQ6uC7p7AV#decizie"


def lei(v):
    return "—" if v is None else f"{v:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def pic(r):
    src = pics.get((r or {}).get("img", ""))
    return f'<img src="{src}" alt="" loading="lazy">' if src else '<span class="ph"></span>'


def why(x, r):
    if x["produs_nou"]:
        return "Produs nou. " + x["nota_pret"]
    if r and r.get("use"):
        return f"Montaj ({r['use']}); se listează mereu."
    if r and r.get("fx") and not (r["s"][2] + r["s"][3]):
        return "Cerut explicit pe site."
    if not r or not (r["s"][2] + r["s"][3]):
        return ""
    t = f"Locul {r['rk']} în familie, {str(r['sh']).replace('.', ',')}% din vânzările familiei."
    if r.get("fx"):
        t += " Cerut explicit pe site."
    if x["rol"] == "Vedetă" and r.get("ded"):
        t += (" E și la Dedeman: preț aliniat, avantajul vine din kit." if (x["pret_final"] or 0) <= r["ded"][0] + .01
              else f" E și la Dedeman ({lei(r['ded'][0])}); prețul nu coboară sub pragul de marjă.")
    return t


s = dec["rezumat"]
groups = {}
for x in dec["listare"]:
    groups.setdefault((x["zona"], x["familie"]), []).append(x)
out_by_fam = {}
for code in dec["scoase"]:
    r = rows.get(code)
    if r:
        out_by_fam.setdefault((r["z"], r["fam"]), []).append(r)

new = [x for x in dec["listare"] if x["produs_nou"]]
mk = dec["kit_montaj_exterior"]
sections = []

# listarea pe familii
fam_html = []
for (z, fam) in sorted(groups):
    items = groups[(z, fam)]
    trs = []
    for x in items:
        r = rows.get(x["cod_nou"])
        ded = f'Dedeman {lei(r["ded"][0])}' if r and r.get("ded") else ""
        old = f'<br><del>{lei(x["pret_nivel_sau_lista"])}</del>' if x["pret_nivel_sau_lista"] and x["pret_final"] and abs(x["pret_final"] - x["pret_nivel_sau_lista"]) > .01 else ""
        badge = {"Vedetă": "ved", "Nou": "new"}.get(x["rol"], "")
        trs.append(f'<tr><td class="im">{pic(r)}</td><td class="cd"><b>{escape(x["cod_nou"])}</b><small>{escape(x["cod_vechi"])}</small></td>'
                   f'<td class="nm">{escape(x["denumire"])}</td><td><span class="tag {badge}">{escape(x["rol"])}</span>{" <span class=\"tag nmc\">N&amp;M · preț fix</span>" if x["noel_marquet"] else ""}</td>'
                   f'<td class="num"><b>{lei(x["pret_final"])}</b>{old}</td><td class="mt">{escape(x["montaj"])}</td><td class="mt">{escape(ded)}</td><td class="why">{escape(why(x, r))}</td></tr>')
    gone = out_by_fam.get((z, fam), [])
    fam_html.append(f'<section class="fam" id="{escape(z + "-" + fam).replace(" ", "-")}"><h3>{escape(z)} · {escape(fam)} <span>{len(items)} coduri listate'
                    f'{f" · {len(gone)} scoase" if gone else ""}</span></h3>'
                    f'<div class="scroll"><table><thead><tr><th></th><th>Cod</th><th>Produs</th><th>Rol</th><th class="num">Preț final (lei, cu TVA)</th><th>Montaj</th><th>La Dedeman</th><th>De ce</th></tr></thead>'
                    f'<tbody>{"".join(trs)}</tbody></table></div>'
                    + (f'<details><summary>Ce scoatem din {escape(fam.lower())} ({len(gone)})</summary><p class="gone">{", ".join(escape(g["n"] + " (" + g["c"] + ")") for g in sorted(gone, key=lambda g: g["rk"]))}</p></details>' if gone else "")
                    + '</section>')

kits = "".join(
    f'<div class="kit"><div class="pair">{pic(rows.get(k["ancadrament"]))}{pic(rows.get(k["solbanc"]))}</div>'
    f'<p><b>{k["buc_ancadrament"]} × {escape(k["ancadrament"])}</b> ({escape(k["ancadrament_vechi"])}) + <b>{k["buc_solbanc"]} × {escape(k["solbanc"])}</b> ({escape(k["solbanc_vechi"])})'
    f'{" + kit montaj" if k["cu_kit_montaj"] else ""}</p><p class="price"><del>{lei(k["pret_intreg"])} lei</del> <b>{lei(k["pret_kit"])} lei</b> <small>−{k["reducere_procent"]}% la profile</small></p></div>'
    for k in dec["kituri_fereastra"])
mk_rows = "".join(f'<li><b>{escape(c["cod"])}</b> · {escape(c["rol"])} · {c["buc"]} buc. × {lei(c["pret"])} lei</li>' for c in mk["componente"])
new_html = "".join(
    f'<div class="kit"><div class="pair">{pic(rows.get(x["cod_nou"]))}</div><p><b>{escape(x["cod_nou"])}</b><br>{escape(x["denumire"])}</p>'
    f'<p class="price"><b>{lei(x["pret_final"])} lei</b></p><p class="small">{escape(x["nota_pret"])}</p>'
    f'<p class="small">{escape(rows.get(x["cod_nou"], {}).get("ref", ""))}</p></div>' for x in new)

toc = "".join(f'<a href="#{escape(z + "-" + f).replace(" ", "-")}">{escape(z)} · {escape(f)} <b>{len(groups[(z, f)])}</b></a>' for z, f in sorted(groups))

html = f"""<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Propunere listare decoflairhub.ro — de verificat</title>
<meta name="claude:search" content="Document de verificat pentru colegi: propunerea de produse pentru un magazin online nou de profile decorative de exterior și interior. Cifre de rezumat, regulile de montaj și de preț, produsele noi cu preț calculat, kitul de montaj și kiturile fereastră cu preț de pachet, apoi tabelele pe familii cu poză, cod, rol, preț final și motiv, plus lista codurilor scoase și întrebările deschise.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#141414);--ink:light-dark(#1d1d1b,#ecebe6);--mute:light-dark(#66645e,#a6a39a);--line:light-dark(#e4e0d7,#30302e);--sand:light-dark(#f4ecdd,#2a251c);--acc:light-dark(#b54708,#ffa45c);--pick:light-dark(#1b4f8a,#86b6ef);--pickbg:light-dark(#e6eef8,#18293d)}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.15;margin:0}}
a{{color:var(--pick)}}:focus-visible{{outline:3px solid var(--pick);outline-offset:2px}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 clamp(14px,3vw,32px)}}
header{{background:var(--sand);padding:36px 0 26px;border-bottom:1px solid var(--line)}}
header h1{{font-size:clamp(28px,4vw,44px)}}header p{{max-width:75ch;margin:10px 0 0}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:8px;overflow:hidden;margin-top:22px}}
.stats div{{background:var(--bg);padding:12px 16px}}.stats b{{display:block;font:700 28px/1.1 Archivo,Inter;font-variant-numeric:tabular-nums}}.stats span{{color:var(--mute);font-size:14px}}
main section.blk{{padding:30px 0 8px}}main h2{{font-size:clamp(22px,2.8vw,30px);margin-bottom:12px}}
.rules{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
.card{{border:1px solid var(--line);border-radius:10px;padding:16px 18px}}.card h3{{font-size:18px;margin-bottom:6px}}.card ul{{margin:0;padding-left:18px}}.card li{{margin:4px 0}}
.check{{background:var(--pickbg);border-radius:10px;padding:16px 20px}}.check ol{{margin:6px 0 0;padding-left:20px}}.check li{{margin:6px 0}}
.kits{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
.kit{{border:1px solid var(--line);border-radius:10px;padding:14px}}.kit p{{margin:8px 0 0}}.kit .pair{{display:flex;gap:8px}}
.kit img,.kit .ph{{width:64px;height:64px;border-radius:6px;object-fit:cover;background:var(--sand)}}
.price b{{font:700 22px Archivo,Inter;color:var(--acc)}}.price del,.small,.price small{{color:var(--mute)}}.small{{font-size:13px}}
.toc{{display:flex;flex-wrap:wrap;gap:6px}}.toc a{{border:1px solid var(--line);border-radius:99px;padding:4px 12px;font-size:14px;text-decoration:none;color:var(--ink)}}.toc b{{color:var(--acc)}}
.fam{{margin:26px 0}}.fam h3{{font-size:20px;margin-bottom:8px}}.fam h3 span{{font:400 14px Inter;color:var(--mute);margin-left:6px}}
.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}
th,td{{padding:8px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}th{{font-size:12px;color:var(--mute);background:var(--sand);white-space:nowrap}}
td.im img,td.im .ph{{width:52px;height:52px;border-radius:5px;object-fit:cover;display:block;background:var(--sand)}}
.cd b{{display:block;font-family:Archivo,Inter}}.cd small{{color:var(--mute)}}.nm{{max-width:34ch;line-height:1.35}}
.num{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}.num del{{color:var(--mute);font-size:12px}}
.mt{{font-size:12px;max-width:18ch}}.why{{font-size:12px;color:var(--mute);max-width:30ch}}
.tag{{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;background:var(--sand);white-space:nowrap}}.tag.ved{{background:var(--acc);color:var(--bg)}}.tag.new{{background:var(--pick);color:var(--bg)}}.tag.nmc{{background:var(--pickbg);color:var(--pick)}}
details{{margin-top:8px}}summary{{cursor:pointer;color:var(--mute);font-size:14px}}.gone{{font-size:13px;color:var(--mute)}}
footer{{color:var(--mute);font-size:13px;padding:30px 0 50px}}
@media(max-width:700px){{table thead{{display:none}}tr{{display:grid;grid-template-columns:60px 1fr;gap:2px 10px;padding:10px 0;border-bottom:1px solid var(--line)}}td{{border:0;padding:2px 0}}td.im{{grid-row:span 3}}td.num{{text-align:left}}td:empty{{display:none}}}}
</style></head><body>
<header><div class="wrap">
<h1>Propunere listare decoflairhub.ro</h1>
<p>Ce punem pe site și la ce preț, ca să verificați. Ideea: un site curat, pentru prima alegere a clientului. Din fiecare familie intră ce se vinde, plus câteva vedete de preț și kituri pentru fereastră. Corecturile se fac în <a href="{CALC}">calculatorul comun, foaia „Decizie decoflairhub.ro”</a>. Situația din {escape(dec["actualizat"])}.</p>
<div class="stats"><div><b>{s["listate"]}</b><span>coduri listate</span></div><div><b>{s["exterior"]}</b><span>exterior</span></div><div><b>{s["interior"]}</b><span>interior</span></div><div><b>{s["vedete"]}</b><span>vedete de preț</span></div><div><b>{len(new)}</b><span>produse noi</span></div><div><b>{len(dec["scoase"])}</b><span>coduri scoase</span></div><div><b>{s["kituri"] + 1}</b><span>kituri (montaj + fereastră)</span></div></div>
</div></header>
<main class="wrap">
<section class="blk"><div class="check"><h2>Ce vă rugăm să verificați</h2><ol>
<li><b>Prețul vedetelor de exterior.</b> Codurile care se vând și la Dedeman au prețul aliniat cu Dedeman, cu terminație ,90. Exemplu: DFA102 (NA102) la 61,90 lei în loc de 74,90. Nu coborâm sub Dedeman, ca să nu intrăm în conflict cu lanțurile DIY. E bine așa?</li>
<li><b>Produsele noi de 3 cm</b> (FUGA PANEL 1 și SIDING PANEL 1): preț calculat 139,90 lei. Trebuie verificat la fabricadeprofile.ro; dimensiunile SIDING PANEL 1 sunt de confirmat.</li>
<li><b>Kitul de montaj exterior</b> (ADRo-Fix + ADRo-Kit A+B + ADRo-Quartz, câte 1 buc.): ajunge pentru o fereastră sau trebuie alte cantități?</li>
<li><b>Codurile scoase</b> din fiecare familie (lista e sub fiecare tabel): lipsește ceva ce clienții cer des?</li>
<li><b>Domostyl</b> rămâne cu adezivul recomandat de producător, nu cu kitul ADRo. Corect?</li>
</ol></div></section>

<section class="blk"><h2>Regulile</h2><div class="rules">
<div class="card"><h3>Ce intră</h3><ul><li>În fiecare familie, codurile se ordonează după vânzări (2025 + 2026 la zi, toate canalele).</li><li>Primele 2 sunt vedete de preț, apoi best-selleri până la numărul de coduri stabilit pentru familie. Restul nu intră.</li><li>Intră mereu: NCL113, NCL114, FUGA PANEL 1 de 4 cm, produsele noi de 3 cm, kitul de montaj și adezivii de interior.</li></ul></div>
<div class="card"><h3>Montaj</h3><ul><li><b>Exterior:</b> kit ADRo: ADRo-Fix (lipire), ADRo-Kit A+B (îmbinare), ADRo-Quartz (finisare). Doar pentru exterior.</li><li><b>ADRo-EPS:</b> doar interior, doar baghetele LX (Dynamic).</li><li><b>Interior Noël &amp; Marquet:</b> Adefix (lipire) + Adefix Plus (îmbinare).</li></ul></div>
<div class="card"><h3>Prețuri</h3><ul><li>Exterior: prețul clasei de dimensiune; vedetele aliniate la Dedeman, cu prag de marjă.</li><li>Interior Noël &amp; Marquet (Arstyl, Wallstyl, Nomastyl, Domostyl): prețul de listă, nu se modifică.</li><li>Celelalte vedete de interior: doar discount, maximum 20%.</li></ul></div>
</div></section>

<section class="blk"><h2>Produse noi</h2><div class="kits">{new_html}</div></section>

<section class="blk"><h2>Kituri</h2><div class="kits">
<div class="kit"><h3>Kit montaj exterior ADRo</h3><ul class="small" style="padding-left:18px">{mk_rows}</ul><p class="price"><del>{lei(mk["pret_intreg"])} lei</del> <b>{lei(mk["pret_kit"])} lei</b> <small>−{mk["reducere_procent"]}%</small></p></div>
{kits}</div><p class="small">Kit fereastră: 3 ancadramente pe trei laturi + 1 solbanc jos, cu preț de pachet. Avantajul față de raftul DIY vine din pachet, nu din prețul pe bucată.</p></section>

<section class="blk"><h2>Listarea pe familii</h2><nav class="toc" aria-label="Familii">{toc}</nav>
{"".join(fam_html)}</section>
</main>
<footer class="wrap">Prețuri în lei, cu TVA. Despre vânzări pagina arată doar locul în familie și ponderea; valorile, costurile și marjele rămân în calculatorul intern. Coloana „La Dedeman” e prețul public de pe dedeman.ro.</footer>
</body></html>"""
OUT.write_text(html)
print(OUT, round(len(html) / 1024), "KB")
