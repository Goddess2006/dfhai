"""Paginile de produs și de categorie, mai aerisite.

Textele lungi (`.prose.rich-body`) erau o singură coloană îngustă lipită de stânga. Aici sunt
rearanjate după generare: cuprins lipicios în stânga, secțiunile în carduri pe două coloane,
specificațiile pe grupuri, întrebările ca acordeon. Fișa de produs primește și avantajele ca
iconițe, legături utile, produse potrivite și o bară de cumpărare care rămâne la vedere.
Comportamentul din pagină este în `produs-extra.js`.
"""
import re
from html import escape, unescape

BLOCK = re.compile(r'<(div|section|article) class="prose rich-body">(.*?)</\1>', re.S)
H2 = re.compile(r"<h2[^>]*>(.*?)</h2>", re.S)


def slug(text, used):
    s = re.sub(r"[^a-z0-9]+", "-", unescape(re.sub(r"<[^>]+>", "", text)).lower()
               .translate(str.maketrans("ăâîșşțţ", "aaisstt"))).strip("-")[:40] or "sectiune"
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s


def plain_len(html):
    return len(re.sub(r"<[^>]+>", "", html))


def faq_details(body):
    """Întrebările scrise ca h3 + paragrafe devin acordeon."""
    parts = re.split(r"(<h3[^>]*>.*?</h3>)", body, flags=re.S)
    out = [parts[0]]
    for i in range(1, len(parts), 2):
        q = re.sub(r"</?h3[^>]*>", "", parts[i])
        out.append(f'<details><summary>{q}</summary>{parts[i + 1]}</details>')
    return "".join(out)


def spec_groups(body):
    """Specificațiile (h3 + tabel) devin grupuri separate, așezate în grilă."""
    groups = re.findall(r"<h3[^>]*>(.*?)</h3>\s*(<table.*?</table>)", body, flags=re.S)
    if not groups:
        return body
    rest = re.sub(r"<h3[^>]*>.*?</h3>\s*<table.*?</table>", "", body, flags=re.S).strip()
    return rest + '<div class="df-specgrid">' + "".join(
        f'<div class="df-spec"><h3>{t}</h3>{tbl}</div>' for t, tbl in groups) + "</div>"


def tidy(inner):
    """Textele preluate din decoflair.ro au <div>-uri neînchise și rânduri goale: le scoatem înainte de rearanjare."""
    inner = re.sub(r"</?div[^>]*>", "", inner)
    inner = re.sub(r"<p>\s*(<br\s*/?>\s*)*</p>", "", inner)
    return re.sub(r"(?<=</p>)\s*<br\s*/?>", "", inner)


def airy_block(inner, toc_label="Pe această pagină"):
    inner = tidy(inner)
    pieces = H2.split(inner)
    lead, sections, used = pieces[0].strip(), [], set()
    for i in range(1, len(pieces), 2):
        title, body = pieces[i], pieces[i + 1].strip()
        sid = slug(title, used)
        name = unescape(re.sub(r"<[^>]+>", "", title)).strip()
        kind = ""
        if re.match(r"(Întrebări|Intrebari)", name):
            body, kind = faq_details(body), " df-faqsec df-wide"
        elif "<table" in body:
            body, kind = spec_groups(body), " df-wide"
        elif plain_len(body) > 650 or "<pre" in body or "<code" in body:
            kind = " df-wide" + (" df-cols" if plain_len(body) > 650 and "<ul" not in body and "<ol" not in body else "")
        if "<ul" in body or "<ol" in body:
            kind += " df-list"
        sections.append((sid, title, name, body, kind))
    # cardurile pe jumătate merg în perechi de lungimi apropiate; unul rămas singur trece pe toată lățimea
    narrow = []

    def widen(i):
        sid, title, name, body, kind = sections[i]
        sections[i] = (sid, title, name, body, kind + " df-wide")

    for i, sec in enumerate(sections):
        if "df-wide" in sec[4]:
            if len(narrow) == 1:
                widen(narrow.pop())
            continue
        narrow.append(i)
        if len(narrow) == 2:
            a_, b_ = (plain_len(sections[j][3]) for j in narrow)
            if max(a_, b_) > 2.2 * max(1, min(a_, b_)):
                widen(narrow[0])
                narrow = [narrow[1]]
            else:
                narrow = []
    if narrow:
        widen(narrow[0])
    if len(sections) < 2:  # text scurt: doar mai mult aer, fără cuprins
        return f'<div class="df-read df-read-solo"><div class="df-flow">{inner}</div></div>'
    toc = "".join(f'<a href="#{sid}" data-df-toc>{escape(name)}</a>' for sid, _, name, _, _ in sections)
    secs = "".join(f'<section class="df-sec{kind}" id="{sid}" data-df-reveal><h2>{title}</h2>{body}</section>'
                   for sid, title, _, body, kind in sections)
    lead = f'<div class="df-lead" data-df-reveal>{lead}</div>' if plain_len(lead) else ""
    return (f'<div class="df-read"><nav class="df-toc" aria-label="{toc_label}"><p>{toc_label}</p>{toc}</nav>'
            f'<div class="df-flow">{lead}<div class="df-secs">{secs}</div></div></div>')


def airy(html):
    return BLOCK.sub(lambda m: airy_block(m.group(2)), html)


# ---------------------------------------------------------------- fișa de produs

def advantages(atr, root):
    """Până la patru avantaje, numai din specificațiile produsului (nimic inventat)."""
    out = []
    groups = {}
    for g, k, v in atr or []:
        groups.setdefault(g, {})[k] = v
    props = groups.get("Proprietăți", {})
    for key, label, icon in (("Rezistență la umiditate", "Rezistent la umiditate", "drop"),
                             ("Rezistență la îngheț-dezgheț", "Rezistă la îngheț-dezgheț", "snow"),
                             ("Rezistență UV", "Rezistent la UV", "sun"),
                             ("Rezistență la impact", "Rezistent la lovituri", "shield")):
        if props.get(key, "").lower().startswith("da"):
            out.append((label, icon))
    flat = {k: v for g in groups.values() for k, v in g.items()}
    mount = flat.get("Mod de montaj", "")
    if "lipire" in mount.lower():
        out.insert(0, ("Se montează prin lipire", "glue"))
    if flat.get("Vopsibil", "").lower().startswith("da"):
        out.append(("Se poate vopsi", "brush"))
    if flat.get("Finisaj", "").lower().startswith("preamors") or "preamors" in flat.get("Suprafață", "").lower():
        out.append(("Preamorsat din fabrică", "brush"))
    if flat.get("Flexibil", "").lower().startswith("da"):
        out.append(("Flexibil, pentru suprafețe curbe", "curve"))
    seen, uniq = set(), []
    for label, icon in out:
        if label not in seen:
            seen.add(label)
            uniq.append((label, icon))
    return uniq[:4]


ICONS = {
    "drop": '<path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/>',
    "snow": '<path d="M12 2v20M4.9 6.5l14.2 11M4.9 17.5l14.2-11M9 4l3 3 3-3M9 20l3-3 3 3"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "shield": '<path d="M12 3l7 3v6c0 4.4-3 7.6-7 9-4-1.4-7-4.6-7-9V6z"/>',
    "glue": '<path d="M8 3h8v5H8zM10 8v3h4V8M9 11h6l1 10H8z"/>',
    "brush": '<path d="M14 3l7 7-7 4-4-4zM10 10l-6 6c-1 1-1 3 0 4s3 1 4 0l6-6"/>',
    "curve": '<path d="M3 18c4 0 4-12 9-12s5 12 9 12"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M8 15h2M12 15h2M16 11v6"/>',
    "frame": '<rect x="4" y="3" width="16" height="18"/><rect x="8" y="7" width="8" height="10"/>',
    "book": '<path d="M4 4h7v16H4zM13 4h7v16h-7z"/>',
    "truck": '<path d="M2 6h12v10H2zM14 10h4l3 3v3h-7"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
}


def icon(name):
    return (f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def advantages_markup(items):
    if not items:
        return ""
    return ('<ul class="df-adv" data-df-reveal>' + "".join(
        f"<li>{icon(i)}<span>{escape(t)}</span></li>" for t, i in items) + "</ul>")


def useful_links(base, cat_id, root):
    links = [("Calculează necesarul de materiale", "Adeziv, rășină și bare, pe metri liniari", "necesar-materiale/", "calc")]
    conf = {"148": ("Configurator ferestre", "Vezi profilul pe fereastra ta", "configuratoare/ferestre/"),
            "151": ("Configurator ferestre", "Ancadrament și solbanc, împreună", "configuratoare/ferestre/"),
            "138": ("Configurator plinte", "Calculează plintele pe cameră", "configuratoare/plinte/"),
            "143": ("Configurator chenare", "Desenează chenarele pe perete", "configuratoare/chenare/"),
            "139": ("Configurator chenare", "Brâie și chenare pe perete", "configuratoare/chenare/")}.get(cat_id)
    if conf:
        links.append((*conf, "frame"))
    links.append(("Ghiduri de montaj", "Pașii, sculele și greșelile de evitat", "ghiduri/", "book"))
    links.append(("Livrare și retur", "Termene, costuri și ambalare", "informatii/", "truck"))
    return ('<section class="df-links" data-df-reveal><h2>Linkuri utile</h2><div>' + "".join(
        f'<a href="{base}{href}index.html">{icon(i)}<span><b>{escape(t)}</b><small>{escape(s)}</small></span></a>'
        for t, s, href, i in links) + "</div></section>")


def piece_metres(x):
    """Lungimea unei bucăți, în metri, dacă produsul se vinde la bară (ex. 2000 mm)."""
    for text in (x.get("dim") or "", x.get("nm") or "", x.get("h1") or ""):
        m = re.search(r"L\s*=\s*(\d{3,4})\s*mm", text) or re.search(r"[xX×]\s*(\d{3,4})\b(?!\s*x)", text)
        if m and 500 <= int(m.group(1)) <= 3000:
            return int(m.group(1)) / 1000
    return None


def related_markup(base, cards, title, items, note=""):
    if not items:
        return ""
    return (f'<section class="df-rel" data-df-reveal><div class="df-relhead"><h2>{escape(title)}</h2>'
            f'{f"<p>{escape(note)}</p>" if note else ""}</div>'
            f'<div class="grid products df-relgrid">{cards(items, base)}</div></section>')


CSS = """
/* —— citire aerisită: cuprins + carduri —— */
.df-read{display:grid;grid-template-columns:minmax(170px,230px) minmax(0,1fr);gap:clamp(24px,4vw,64px);align-items:start;margin:clamp(40px,6vw,88px) 0}
.df-read-solo{grid-template-columns:minmax(0,1fr)}
.df-read-solo .df-flow{max-width:none;columns:2 26rem;column-gap:clamp(28px,4vw,64px)}
.df-read-solo .df-flow>*{break-inside:avoid}
.df-toc{position:sticky;top:24px;display:flex;flex-direction:column;gap:.15rem;padding-left:14px;border-left:1px solid var(--line);font-size:.88rem}
.df-toc p{margin:0 0 .6rem;font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;font-weight:700;color:var(--olive)}
.df-toc a{color:var(--muted);text-decoration:none;padding:.32rem 0;line-height:1.3;transition:color .2s,transform .2s}
.df-toc a:hover{color:var(--ink);transform:translateX(3px)}
.df-toc a[aria-current=true]{color:var(--ink);font-weight:650;box-shadow:-15px 0 0 -13px var(--olive)}
.df-flow{min-width:0}
.df-lead{font:clamp(1.15rem,1.6vw,1.42rem)/1.55 var(--serif);max-width:none;margin:0 0 clamp(28px,4vw,48px);color:var(--ink)}
.df-lead p{margin:0 0 .8rem}.df-lead img,.df-sec img{display:block;max-width:100%;height:auto;margin:1.4rem 0}.df-lead img{width:100%;max-height:440px;object-fit:cover}.df-lead strong{font-weight:400;color:var(--olive)}
.df-secs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(16px,2vw,26px)}
.df-sec{background:var(--white);border:1px solid var(--line);padding:clamp(22px,3vw,40px);scroll-margin-top:24px;min-width:0}
.df-sec h2{font-size:clamp(1.5rem,2.3vw,2.1rem);margin:0 0 1rem}
.df-sec p{line-height:1.7;margin:0 0 .9rem}.df-sec>:last-child{margin-bottom:0}
.df-wide{grid-column:1/-1}
.df-sec.df-wide:not(.df-faqsec) > p,.df-sec.df-wide > ul,.df-sec.df-wide > ol{max-width:75ch}
@media (min-width:1100px){.df-sec.df-wide.df-cols{columns:2;column-gap:clamp(32px,4vw,56px)}.df-sec.df-cols>h2{column-span:all}.df-sec.df-cols>*{break-inside:avoid;max-width:none}}
.df-list ul,.df-list ol{list-style:none;padding:0;margin:0 0 1rem;display:grid;gap:.55rem}
.df-sec.df-wide.df-list ul{grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));max-width:none;column-gap:2rem}
.df-list li{position:relative;padding-left:1.7rem;line-height:1.5}
.df-list li::before{content:"";position:absolute;left:0;top:.32em;width:.95rem;height:.95rem;border-radius:50%;
  background:var(--wash) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%23424a38' stroke-width='2'/%3E%3C/svg%3E") center/80% no-repeat}
.df-sec pre,.df-sec code{white-space:pre-wrap;background:var(--wash);padding:.15rem .4rem}
.df-sec pre{padding:1rem 1.2rem}
.df-specgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(19rem,1fr));gap:clamp(14px,2vw,24px)}
.df-spec h3{font:650 .74rem/1.2 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--olive);margin:0 0 .6rem}
.df-spec table,.df-sec table{width:100%;border-collapse:collapse;font-size:.92rem}
.df-sec th,.df-sec td{text-align:left;vertical-align:top;padding:.55rem 0;border-bottom:1px solid var(--line);font-weight:400}
.df-sec th{color:var(--muted);width:46%;padding-right:1rem}
.df-faqsec details{border-top:1px solid var(--line);padding:0}
.df-faqsec details:last-child{border-bottom:1px solid var(--line)}
.df-faqsec summary{cursor:pointer;list-style:none;padding:1.05rem 2.4rem 1.05rem 0;font-weight:600;position:relative}
.df-faqsec summary::-webkit-details-marker{display:none}
.df-faqsec summary::after{content:"+";position:absolute;right:.3rem;top:.7rem;font:300 1.6rem/1 system-ui;color:var(--olive);transition:transform .25s}
.df-faqsec details[open] summary::after{transform:rotate(45deg)}
.df-faqsec details p{margin:0 0 1.1rem;max-width:75ch;color:var(--muted)}
.df-faqsec{display:block}
@media (min-width:1000px){.df-faqsec{columns:2;column-gap:3rem}.df-faqsec h2{column-span:all}.df-faqsec details{break-inside:avoid}}
/* —— fișa de produs —— */
.df-adv{list-style:none;margin:clamp(28px,4vw,56px) 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:1px;background:var(--line);border:1px solid var(--line)}
.df-adv li{display:flex;align-items:center;gap:.9rem;padding:1.2rem 1.3rem;background:var(--paper);font-weight:600;font-size:.92rem;line-height:1.3}
.df-adv svg{flex:none;color:var(--olive)}
.df-meter{margin:.2rem 0 1rem;font-size:.92rem;color:var(--muted)}
.df-meter b{color:var(--ink);font-variant-numeric:tabular-nums}
.df-links{margin:clamp(40px,6vw,80px) 0}
.df-links h2,.df-rel h2{font-size:clamp(1.7rem,2.6vw,2.4rem);margin-bottom:1.2rem}
.df-links>div{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:clamp(12px,1.6vw,20px)}
.df-links a{display:flex;gap:1rem;align-items:flex-start;padding:1.3rem;border:1px solid var(--line);background:var(--white);color:inherit;text-decoration:none;
  transition:transform .25s ease,box-shadow .25s ease,border-color .25s}
.df-links a:hover{transform:translateY(-3px);box-shadow:0 14px 28px rgba(35,39,32,.08);border-color:#c9c6b8}
.df-links svg{flex:none;color:var(--olive)}
.df-links b{display:block;margin-bottom:.2rem}.df-links small{color:var(--muted);line-height:1.4}
.df-rel{margin:clamp(40px,6vw,80px) 0}
.df-relhead{display:flex;justify-content:space-between;align-items:end;gap:1rem;flex-wrap:wrap}
.df-relhead p{margin:0 0 1.2rem;color:var(--muted)}
.card{transition:transform .25s ease,box-shadow .25s ease}
.card:hover{transform:translateY(-4px);box-shadow:0 16px 32px rgba(35,39,32,.09)}
.card img{transition:transform .5s ease}.card:hover img{transform:scale(1.035)}
.card a{overflow:hidden}
[data-gallery]{cursor:zoom-in}
.df-box{position:fixed;inset:0;z-index:100;background:rgba(24,26,22,.92);display:grid;place-items:center;padding:3vw}
.df-box[hidden]{display:none}
.df-box img{width:auto;height:auto;max-width:min(1200px,94vw);max-height:84vh;box-shadow:0 20px 60px rgba(0,0,0,.4)}
.df-box p{position:absolute;bottom:2.2vh;left:0;right:0;text-align:center;color:#eee;font-size:.9rem;margin:0}
.df-box button{position:absolute;background:none;border:0;color:#fff;font:300 2.6rem/1 system-ui;cursor:pointer;padding:.6rem 1rem}
.df-box .df-x{top:1vh;right:1vw;font-size:2.2rem}.df-box .df-prev{left:1vw}.df-box .df-next{right:1vw}
.df-buy{position:fixed;left:0;right:0;bottom:0;z-index:60;background:rgba(249,248,244,.97);border-top:1px solid var(--line);
  backdrop-filter:blur(6px);transform:translateY(110%);transition:transform .3s ease;box-shadow:0 -8px 24px rgba(0,0,0,.06)}
.df-buy.on{transform:none}
.df-buy>div{display:flex;align-items:center;gap:1rem;padding:.7rem 0}
.df-buy span{flex:1;min-width:0;font-size:.9rem;line-height:1.3}.df-buy span b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.df-buy .button{min-height:40px}
html.df-anim [data-df-reveal]{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s ease}
html.df-anim [data-df-reveal].df-in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){html.df-anim [data-df-reveal]{opacity:1;transform:none;transition:none}
  .card,.card img,.df-links a,.df-buy{transition:none}}
@media (max-width:900px){
  .df-read{grid-template-columns:minmax(0,1fr);gap:18px}
  .df-toc{position:sticky;top:0;z-index:20;flex-direction:row;overflow-x:auto;gap:.4rem;border:0;padding:.6rem 0;background:var(--paper);
    margin:0 -4px;scrollbar-width:none}
  .df-toc p{display:none}
  .df-toc a{flex:none;padding:.4rem .8rem;border:1px solid var(--line);border-radius:999px;background:var(--white);font-size:.82rem}
  .df-toc a[aria-current=true]{background:var(--olive);color:#fff;box-shadow:none}
  .df-secs{grid-template-columns:minmax(0,1fr)}
  .df-sec{scroll-margin-top:64px}
}
"""
