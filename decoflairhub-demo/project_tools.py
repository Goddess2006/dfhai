"""Public catalog data and views for material estimates and made-to-measure requests."""
from base64 import b64encode
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
CONTACT = "office@decoflair.ro"


def product_data(site, out, noel):
    groups = {"arcade": [], "coloane": [], "baze": [], "capiteluri": [], "exterior": [], "interior": []}
    rates = json.loads((ROOT / "consum-interior.json").read_text())
    source = (REPO / "nmc-configurator-exterior/configurator.html").read_text()
    catalog_text = source.split("const catalog = [", 1)[1].split("\n  ].map(", 1)[0]
    exterior_sizes = {}
    for line in catalog_text.splitlines():
        if not line.lstrip().startswith('["'):
            continue
        _, code, width, depth, length, _, measure, _, _, adro = json.loads(line.strip().rstrip(","))
        if adro and measure in ("line", "area") and width and depth and length:
            exterior_sizes.setdefault((code.casefold(), length), set()).add((width, depth))
    for pid, row in site.products.items():
        category = row["categorie_id"]
        memberships = set(re.findall(r"\d+", row["toate_categoriile_id"])) | {category}
        dimensions = [numeric(row.get("atr: " + name + " (mm)", "")) for name in ("Lățime", "Grosime", "Înălțime", "Lungime")]
        width, depth, height, length = dimensions
        item = {
            "id": pid, "label": row["nume"], "code": row["cod_produs"],
            "path": "/" + site.product_path(pid), "image": row["imagine_principala"],
            "width": width, "depth": depth or height, "length": length,
        }
        if memberships & {"148", "151", "153", "218"}:
            groups["arcade"].append({**item, "category": {"148": "Ancadramente", "151": "Solbancuri", "153": "Cornișe", "218": "Arcade existente"}.get(category, "Profile de fațadă")})
        if memberships & {"152", "223"}:
            name = row["nume"].casefold()
            group = ("baze" if re.search(r"\bbaz[aăe]\b", name) else
                     "capiteluri" if "capitel" in name or "223" in memberships else "coloane")
            groups[group].append(item)
        if memberships & {"148", "149", "151", "153", "154", "145"} and "adro" in row["producator"].casefold() and length:
            sizes = exterior_sizes.get((row["cod_produs"].casefold(), length), set())
            face, thickness = next(iter(sizes)) if len(sizes) == 1 else (None, None)
            groups["exterior"].append({**item, "width": face, "depth": thickness})
        if pid in rates:
            photos = noel.get(pid, [])
            groups["interior"].append({**item, **rates[pid], "image": photos[0].public if photos else item["image"]})
    for entries in groups.values():
        entries.sort(key=lambda item: (item.get("category", ""), item["code"].casefold(), item["label"]))
    (out / "date-proiecte.json").write_text(json.dumps(groups, ensure_ascii=False, separators=(",", ":")))
    catalog = REPO / "decoflairhub-catalog-2027/livrare"
    dest = out / "catalog-2027"
    dest.mkdir(exist_ok=True)
    artifact = (catalog / "DecoFlairHub-Catalog-2027-interactiv.html").read_text()
    artifact = artifact.replace('<a href="#cuprins">Cuprins</a>', '<a href="../">Înapoi la magazin</a><a href="#cuprins">Cuprins</a>', 1)
    artifact = artifact.replace('href="DecoFlairHub-Catalog-2027-A4.pdf" download', 'href="#descarca-brosura" data-catalog-pdf', 1)
    artifact = artifact.replace("</body>", '<script src="descarcare.js" defer></script></body>', 1)
    (dest / "index.html").write_text(artifact)
    payload = b64encode((catalog / "DecoFlairHub-Catalog-2027-A4.pdf").read_bytes()).decode()
    (dest / "brosura.js").write_text(f'window.decoFlairBrochure = "{payload}";\n')
    (dest / "DecoFlairHub-Catalog-2027-A4.pdf").unlink(missing_ok=True)
    (out / "_headers").unlink(missing_ok=True)
    shutil.copyfile(ROOT / "catalog-download.js", dest / "descarcare.js")
    shutil.copyfile(REPO / "nmc-calculator-oferta/data/lib/jspdf.umd.min.js", out / "assets/jspdf.umd.min.js")


def numeric(value):
    clean = value.strip().replace(",", ".")
    return float(clean) if re.fullmatch(r"\d+(?:\.\d+)?", clean) and float(clean) > 0 else None


def materials_view(base):
    return f'''<nav class="inline tools-jumps" aria-label="Tipul de proiect">
      <a class="button secondary" href="#exterior-adezivi">Adezivi pentru exterior</a>
      <a class="button secondary" href="#interior-adezivi">Adezivi pentru interior</a>
    </nav>
    <section class="page-block project-tool" data-materials id="exterior-adezivi">
      <header class="material-heading"><h2>Exterior ADRo</h2>
      <p>Adaugă profilele efectiv montate, fără rezerva de debitare. Verifică lățimea de lipire și completează manual cotele lipsă.</p></header>
      <form data-exterior>
        <div data-rows></div>
        <div class="inline tool-actions"><button class="button secondary" type="button" data-add>Adaugă profil</button>
        <button class="button" type="submit">Calculează materialele</button></div>
        <details><summary>Consumuri specifice NMC, ajustabile</summary>
          <div class="project-fields" data-rates></div>
        </details>
      </form>
      <div data-results aria-live="polite"></div>
      <p class="tool-reference">Sursă de calcul <a href="https://www.nmcromania.ro/calculator-adezivi">NMC România</a>.
      Cantitățile sunt estimative. Variantele ADRo Quartz sunt alternative.</p>
    </section>
    <section class="page-block project-tool" data-materials id="interior-adezivi">
      <header class="material-heading"><h2>Interior ADEFIX</h2>
      <p>Alege modelele NOËL &amp; MARQUET pentru care există o rată publicată. Cantitatea se introduce în unitatea afișată pentru model.</p></header>
      <form data-interior>
        <div data-rows></div>
        <div class="inline tool-actions"><button class="button secondary" type="button" data-add>Adaugă profil</button>
        <button class="button" type="submit">Calculează cartușele</button></div>
      </form>
      <div data-results aria-live="polite"></div>
      <p class="tool-reference">Rate per model din <a href="https://noel-marquet.net/en/glue-calculator">calculatorul producătorului</a>.
      Verifică adezivul și consumul pe suportul real, mai ales la montaj pe suport neabsorbant sau în spații umede.</p>
    </section>
    <script src="{base}project-tools.js" defer></script>'''


def quotation_view(base):
    return f'''<div class="quote-layout">
      <form class="project-tool" data-quote>
        <div class="project-fields">
          <label>Produs<select name="kind"><option value="arcade">Arcadă</option><option value="coloane">Coloană / stâlp decorativ</option></select></label>
          <label>Bucăți<input name="quantity" type="number" min="1" max="200" value="1" required></label>
          <label class="tool-wide">Caută model sau cod<input type="search" data-model-search placeholder="Ex. NA147, NFC101"></label>
          <label class="tool-wide">Model<select name="model" required></select></label>
          <label data-x-label>Lățime la bază X (mm)<input name="x" type="number" min="1" max="20000" required></label>
          <label data-y-label>Înălțimea arcadei Y (mm)<input name="y" type="number" min="1" max="20000" required></label>
        </div>
        <fieldset data-column hidden disabled><legend>Detalii coloană</legend><div class="project-fields">
          <label>Ce ai măsurat la X?<select name="measure"><option>Diametru</option><option>Circumferință</option></select></label>
          <label>Finisaj<select name="finish"><option>Lis</option><option>Canelat</option></select></label>
          <label>Bază (cod model)<select name="base"></select></label>
          <label>Capitel (cod model)<select name="capital"></select></label>
          <small class="tool-wide">Poți selecta și un cod de capitel pentru bază. Verificăm compatibilitatea la ofertare.</small>
        </div></fieldset>
        <div class="project-fields quote-contact">
          <label>Nume<input name="customer" autocomplete="name" maxlength="100" required></label>
          <label>E-mail<input name="email" type="email" autocomplete="email" maxlength="150" required></label>
          <label>Telefon (opțional)<input name="phone" type="tel" autocomplete="tel" maxlength="45"></label>
          <label class="tool-wide">Observații (opțional)<textarea name="notes" rows="3" maxlength="650" placeholder="Montaj, suport, bază sau capitel ales împreună cu un consultant"></textarea></label>
        </div>
        <button class="button" type="submit">Generează cererea PDF</button>
        <p data-quote-status role="status"></p>
        <div class="inline tool-actions" data-quote-actions hidden>
          <a data-quote-pdf class="button secondary" download="Cerere-oferta-DecoFlairHub.pdf">Descarcă PDF-ul</a>
          <a data-quote-email class="button secondary">Deschide e-mailul de ofertă</a>
          <a data-quote-draft class="button secondary" download="Cerere-oferta-DecoFlairHub.eml">Descarcă e-mailul cu PDF atașat</a>
          <button type="button" data-quote-share class="button secondary" hidden>Partajează PDF-ul</button>
        </div>
        <p class="tool-reference">PDF-ul se creează pe dispozitiv. Atașează-l mesajului către <a href="mailto:{CONTACT}">{CONTACT}</a>.
        Cererea este pentru evaluare tehnică și ofertă.</p>
      </form>
      <aside class="config-note">
        <h2>Cum măsori</h2>
        <div data-arch-guide>
          <svg class="arch-diagram" viewBox="0 0 300 180" role="img" aria-label="Semicerc. X este diametrul la bază, Y este înălțimea până la vârf.">
            <path d="M40 130 A110 110 0 0 1 260 130Z" fill="#f3e8e4" stroke="#58403c" stroke-width="2"/>
            <g stroke="#58403c"><path d="M150 20V130" stroke-dasharray="4 3"/><path d="M40 140v18m220-18v18M40 149h220"/></g>
            <g fill="#352a25" font-size="15" font-weight="600"><text x="159" y="79">Y</text><text x="145" y="170">X</text></g>
          </svg>
          <p><strong>X</strong> este lățimea măsurată între capete, la bază. <strong>Y</strong> este înălțimea de la bază până la vârf.</p>
          <p>Pentru o jumătate de cerc, Y = X ÷ 2. Pentru un arc mai puțin înalt, introdu Y măsurat. Înălțimile peste jumătate din X depășesc semicercul.</p>
          <p>Poți solicita o arcadă dintr-un ancadrament, solbanc sau cornișă. Confirmăm fezabilitatea după cote și după modelul profilului.</p></div>
        <div data-column-guide hidden><div class="size-diagram column" aria-hidden="true"><i></i><b>X</b><em>Y</em></div>
          <p><strong>X</strong> este diametrul sau circumferința stâlpului. <strong>Y</strong> este înălțimea zonei de acoperit.</p>
          <p>Verifică spațiul disponibil pentru bază și capitel. Indică adâncimea și forma suportului la observații dacă diferă de un stâlp rotund.</p></div>
        <figure data-model-preview hidden><img alt="" width="420" height="270"><figcaption><a>Vezi fișa modelului</a></figcaption></figure>
      </aside>
    </div>
    <script src="{base}project-tools.js" defer></script>'''
