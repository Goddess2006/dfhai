"""Editorial routes and shared storefront components."""
from html import escape
from urllib.parse import quote

from ambients import interior_picture
from media import SECTIONS

THERMO = "exterior/termosistem-decorativ-placi-decorative-exterior/"
CORNICE = "exterior/cornisa-decorativa-exterior/"
WINDOW = "exterior/ancadramente-ferestre/"
CORNER = "exterior/coltare-polistiren-exterior/"
ACCENTS = "exterior/ornamente-polistiren-3d/"
RAILS = "interior/brau-decorativ-interior/"
NCL113 = "produse/coltar-exterior-ncl113/"

SOCIAL = (
    ("Facebook", "https://www.facebook.com/HubDecoFlair/", '<path fill="currentColor" d="M14 21v-8h3l.5-3H14V8c0-1 .4-1.6 1.8-1.6H18V3.7a22 22 0 0 0-2.7-.2C12.5 3.5 11 5.2 11 8v2H8v3h3v8z"/>'),
    ("Instagram", "https://www.instagram.com/decoflairhub/", '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".75" fill="currentColor"/>'),
    ("X", "https://x.com/decoflairhub", '<path d="M4 4h4l12 16h-4zM20 4 4 20"/>'),
)

GUIDES = (
    ("Chenare decorative", "Alege ritmul și proporțiile înainte să tai primul brâu.", "caroiaj", "inspiratie/articole/chenare-decorative-perete-modele-dimensiuni-proportii/", RAILS, "Vezi brâurile"),
    ("Cornișe pentru lumină indirectă", "Vezi unde poți ascunde banda LED și cum se schimbă lumina din cameră.", "lumina", "inspiratie/articole/cornisa-led-iluminat-indirect-eleganta-interior/", "interior/profil-banda-led/", "Vezi profilele LED"),
    ("Fațade de case", "Leagă ancadramentele, cornișa și colțurile într-o singură compoziție.", "termo-vila", "inspiratie/articole/cele-mai-frumoase-fatade-de-case/", "exterior/", "Vezi gama de exterior"),
    ("Termosistem decorativ", "Alege liniile panoului în funcție de volum, ferestre și lumină.", "termo-detaliu", "inspiratie/termosisteme-decorative/", THERMO, "Vezi panourile"),
    ("Coloane decorative", "Verifică proporțiile corpului, bazei și capitelului.", "comanda", "inspiratie/articole/coloane-decorative-exterior-ghid-alegere-montaj/", "produse-la-comanda/", "Mergi la configurator"),
    ("Plinte decorative", "Alege înălțimea plintei și trecerea dintre pardoseală și perete.", "pardoseala", "inspiratie/articole/cum-alegi-plinta-decorativa-perfecta/", "interior/plinta-polimer-decorativa/", "Vezi plintele"),
)


def picture(base, key, alt=""):
    if key in SECTIONS:
        path, description, width, height = interior_picture(key)
        alt = alt or description
    else:
        path, width, height = f"assets/showroom/{key}.webp", 960, 640
    return (f'<img class="editorial-image" src="{base}{path}" width="{width}" height="{height}" '
            f'alt="{escape(alt)}" loading="lazy" decoding="async">')


def icon(content):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">' + content + '</svg>'


def whatsapp(title, code=""):
    prompt = f"Bună ziua! Mă interesează {title}" + (f" (cod {code})" if code else "") + ". Mă puteți ajuta cu detalii?"
    glyph = icon('<path d="M20.5 11.6a8.6 8.6 0 0 1-12.6 7.6L4 20.3l1-3.8a8.6 8.6 0 1 1 15.5-4.9Z"/><path stroke-linecap="round" d="M9 8.3c-.8.5-.7 2 .7 3.6s3.2 2.8 4.5 2.5c.6-.1 1.1-.7 1.1-1.2"/>')
    return f'<a class="button secondary whatsapp" href="https://wa.me/40765740280?text={quote(prompt)}">{glyph}Întreabă pe WhatsApp</a>'


def accessible_controls():
    glyph = icon('<circle cx="12" cy="4" r="1.5"/><path stroke-linecap="round" stroke-linejoin="round" d="m5 8 7 2 7-2m-7 2v5m0-1-4 6m4-6 4 6"/>')
    return f'''<details class="access-menu" data-accessibility>
      <summary aria-label="Opțiuni de accesibilitate">{glyph}<span>Accesibilitate</span></summary>
      <div class="access-options"><p><strong>Accesibilitate</strong></p>
        <label><input type="checkbox" data-access="large"> Text mărit</label>
        <label><input type="checkbox" data-access="contrast"> Contrast ridicat</label>
        <label><input type="checkbox" data-access="links"> Subliniază linkurile</label>
        <label><input type="checkbox" data-access="motion"> Reduce mișcarea</label>
        <button type="button" class="button secondary" data-access-reset>Resetează</button>
      </div></details>'''


def footer(base, brand):
    social = "".join(f'<a href="{url}" aria-label="{label}">{icon(mark)}</a>' for label, url, mark in SOCIAL)
    policies = (
        ("Plată și livrare", "informatii/plata-si-livrare/"), ("Retur", "informatii/politica-retur/"),
        ("Formular de retur", "retur/"), ("Termeni și condiții", "informatii/termeni-si-conditii/"),
        ("Confidențialitate", "informatii/politica-de-confidentialitate/"),
        ("Politica de cookie-uri", "informatii/politica-de-utilizare-a-cookie-urilor/"),
        ("Sugestii și reclamații", "informatii/sugestii-si-reclamatii/"),
    )
    links = (
        ("Contact", "contact/"), ("Despre Deco&Flair", "despre-noi/"),
        ("Servicii", "servicii/"), ("Ghiduri și inspirație", "ghiduri/"),
        ("Catalog 2027", "catalog-2027/"), ("Producători", "branduri/"), ("Contul meu", "cont/"),
        ("Newsletter", "newsletter/"), ("Harta site-ului", "harta-site/"), ("Accesibilitate", "accesibilitate/"),
        ("Parteneri B2B", "b2b/"), ("Tablouri handmade", "tablouri-decorative/"),
    )
    def column(label, entries):
        anchors = "".join(f'<a href="{base}{path}index.html">{escape(name)}</a>' for name, path in entries)
        return f'<nav aria-label="{label}"><strong>{label}</strong>{anchors}</nav>'
    return f'''<footer class="foot">
      <div class="wrap foot-grid">
        <div>{brand}<address><strong>Deco &amp; Flair Hub SRL</strong><br>
          Str. Renului nr. 3, Sector 2, București<br>CUI RO 54681700 · ONRC J2026031505008<br>
          <a href="tel:+40765740280">0765 740 280</a> · <a href="mailto:office@decoflair.ro">office@decoflair.ro</a>
        </address><nav class="social-links" aria-label="Rețele sociale">{social}</nav></div>
        {column("Comenzi și informații legale", policies)}
        {column("Deco &amp; Flair Hub", links)}
      </div>
      <div class="wrap foot-bottom">
        <small>© Deco&amp;Flair Hub · decoflairhub.ro</small>
        <div class="inline"><a href="https://anpc.ro/">ANPC</a>
        <a class="sal-badge" href="https://reclamatiisal.anpc.ro/"><img src="{base}assets/showroom/anpc-sal.png"
           width="250" height="50" loading="lazy" alt="ANPC · Soluționarea alternativă a litigiilor (SAL)"></a></div>
      </div>
    </footer>'''


def editorial_card(base, title, description, photo, path, label, related=None):
    extra = f' <a class="textlink" href="{base}{related[0]}index.html">{related[1]} →</a>' if related else ""
    return f'''<article class="editorial-card">
      <a class="image-link" href="{base}{path}index.html" aria-label="{escape(label)}">{picture(base, photo)}</a>
      <h3>{escape(title)}</h3><p>{escape(description)}</p>
      <a class="textlink" href="{base}{path}index.html">{escape(label)} →</a>{extra}
    </article>'''


def exterior_zones(base=""):
    entries = (
        ("Colțurile casei", "Marchează muchiile fațadei cu bosaje.", "colturi", CORNER, "Vezi colțarele"),
        ("Ferestre", "Conturează tâmplăria cu ancadramente.", "ferestre", WINDOW, "Vezi ancadramentele"),
        ("Sub streașină", "Încheie fațada cu o cornișă continuă.", "cornisa-exterior", CORNICE, "Vezi cornișele"),
        ("Termic și design", "Folosește panouri decorative pentru a defini suprafețele mari.", "termo-detaliu", THERMO, "Vezi termosistemul"),
    )
    cards = "".join(editorial_card(base, *entry) for entry in entries)
    return f'''<section class="section exterior-zones" id="zone-exterior">
      <div class="sectionhead"><h2>Alege zona fațadei</h2></div>
      <div class="exterior-zone-grid">{cards}</div></section>'''


def thermo_gallery(base="", category=False):
    scenes = (
        ("Vilă contemporană", "termo-vila", "Linii orizontale pe volumul superior al unei vile moderne"),
        ("Detaliu lângă fereastră", "termo-detaliu", "Rosturi în lumina razantă lângă tâmplărie"),
        ("Ansamblu rezidențial", "termo-bloc", "Ritm orizontal pe fațada unui bloc rezidențial modern"),
    )
    gallery = "".join(f'<figure>{picture(base, key, alt)}<figcaption>{title}</figcaption></figure>'
                      for title, key, alt in scenes)
    action_path = "inspiratie/termosisteme-decorative/" if category else THERMO
    action = "Citește ghidul de alegere" if category else "Explorează termosistemul"
    heading = "Idei pentru fațade cu termosistem decorativ" if category else "Termosistem decorativ cu relief"
    return f'''<section class="section thermo-feature" id="termosistem">
      <div class="thermo-copy"><div><p class="kicker">Fațadă · Soluție în prim-plan</p><h2>{heading}</h2></div>
        <div><p>Panourile decorative dau ritm suprafețelor mari. Folosește-le pe un volum, la intrare sau pe întreaga fațadă.
          Compară desenul rosturilor și grosimile înainte să comanzi.</p>
          <a class="button" href="{base}{action_path}index.html">{action}</a></div></div>
      <div class="thermo-scenes">{gallery}</div>
      <div class="thermo-reasons">
        <div><h3>Adaugă textură</h3><p>Rosturile orizontale se citesc în lumină și dau ritm suprafețelor mari.</p></div>
        <div><h3>Subliniază un volum</h3><p>Îmbracă intrarea, nivelul superior sau retragerile de lângă ferestre.</p></div>
        <div><h3>Coordonează finisajele</h3><p>Combină panourile cu tencuială netedă, ancadramente și tâmplărie.</p></div>
      </div>
      <p class="image-note">Ambianțe ilustrative. Grosimea și compatibilitatea cu proiectul de termoizolare se confirmă pentru fiecare sistem.</p>
    </section>'''


def layout_field(base):
    plans = {
        "three": ("Trei panouri verticale", (3, 0), "WL1 · muchie fină", "produse/brau-decorativwl1-wallstyl/"),
        "two": ("Două registre", (4, 4), "WL2 · profil mai lat", "produse/brau-decorativwl2-wallstyl/"),
        "single": ("Chenar de accent", (1, 0), "WL3 · contur discret", "produse/brau-decorativwl3-wallstyl/"),
    }
    scenes = []
    buttons = []
    for key, (title, (top, lower), profile, path) in plans.items():
        check = " checked" if key == "two" else ""
        buttons.append(f'<label><input type="radio" name="wall-layout" value="{key}"{check}> {title}</label>')
        hidden = "" if key == "two" else " hidden"
        top_row = '<div class="panel-row">' + "<i></i>" * top + "</div>"
        bottom_row = '<div class="panel-row lower">' + "<i></i>" * lower + "</div>" if lower else ""
        scenes.append(f'<div class="wall-plan" data-plan="{key}"{hidden}><div class="wall-outline" aria-hidden="true">'
                      + top_row + bottom_row + f'</div><p>{title} · <a href="{base}{path}index.html">{profile}</a></p></div>')
    return f'''<div class="wall-tool" data-wall-tool>
      <fieldset><legend>Alege modelul de caroiaj</legend>{''.join(buttons)}</fieldset>
      <div aria-live="polite">{''.join(scenes)}</div>
      <a class="button" href="{base}{RAILS}index.html#modele-caroiate">Vezi brâurile și modelele</a>
      <a class="textlink" href="{base}configuratoare/chenare/index.html">Calculează necesarul de profile →</a>
    </div>'''


def wall_section(base="", category=False):
    if category:
        entries = (
            ("Două registre", "Dă ritm unui living înalt cu un brâu continuu și chenare mai scurte la bază.", "caroiaj", "produse/brau-decorativwl2-wallstyl/", "Vezi modelul WL2"),
            ("Trei panouri înalte", "Repetă același contur pe un perete lung și păstrează rosturi egale.", "chenare-hol", "produse/brau-decorativwl1-wallstyl/", "Vezi modelul WL1"),
            ("Un perete de accent", "Vopsește profilul în tonul peretelui și lasă umbra să contureze chenarul.", "chenare-dormitor", "produse/brau-decorativwl3-wallstyl/", "Vezi modelul WL3"),
        )
        return f'''<section class="section" id="modele-caroiate"><h2>Modele de caroiaje pentru pereți</h2>
          <p>Idei de compoziție cu brâuri din portofoliul nostru. Ambianțele ilustrează tipul de montaj.</p>
          <div class="guide-grid">{''.join(editorial_card(base, *entry) for entry in entries)}</div></section>'''
    return f'''<section class="wrap section wall-showroom" id="caroiaje">
      <div>{picture(base, "caroiaj", "Perete fildeș cu chenare decorative în două registre")}</div>
      <div class="wall-copy"><h2>Compune un perete cu chenare</h2>
        <p>Compară trei caroiaje și vezi ce brâu poți folosi pentru fiecare.</p>{layout_field(base)}</div>
    </section>'''


def guide_cards(base="", limit=None):
    cards = []
    for title, description, photo, path, category, label in GUIDES[:limit]:
        cards.append(editorial_card(base, title, description, photo, path, "Citește ghidul", (category, label)))
    return '<div class="guide-grid">' + "".join(cards) + "</div>"


def custom_entry():
    return f'''<section class="wrap section custom-entry" id="la-comanda">
      <a class="image-link" href="produse-la-comanda/index.html" aria-label="Configurator arcade și coloane">{picture("", "comanda")}</a>
      <div><h2>Arcade și coloane la comandă</h2>
      <a class="button secondary" href="produse-la-comanda/index.html">Deschide configuratorul</a></div></section>'''
