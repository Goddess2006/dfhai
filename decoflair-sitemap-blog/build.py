"""Generează sitemap-blog.xml (adrese curate /blog/...) din sitemap-journal.xml-ul live al decoflair.ro.
Rulare: python3 decoflair-sitemap-blog/build.py  → decoflair-sitemap-blog/sitemap-blog.xml
Pentru fiecare intrare `index.php?route=journal3/...` citește tagul canonical al paginii (adresa curată).
Articolele fără SEO URL în Journal sunt raportate și se pot completa în OVERRIDE (ID → slug)."""
import re, subprocess, sys
from pathlib import Path
from xml.sax.saxutils import escape

SRC = "https://decoflair.ro/sitemap-journal.xml"
OVERRIDE = {"31": "https://decoflair.ro/blog/profile-decorative-usi-ghid-montaj"}  # articol fără SEO URL
OUT = Path(__file__).resolve().parent / "sitemap-blog.xml"

def get(u):
    return subprocess.run(["curl", "-sL", "--max-time", "30", u], capture_output=True, text=True).stdout

src = get(SRC)
items = re.findall(r"<url><loc><!\[CDATA\[(.*?)\]\]></loc>(.*?)</url>", src, re.S)
rows, warn = [], []
for loc, rest in items:
    lastmod = (re.search(r"<lastmod>([^<]+)", rest) or [None, ""])[1]
    pid = re.search(r"journal_blog_post_id=(\d+)", loc)
    html = get(loc)
    canon = re.search(r'<link href="([^"]*)" rel="canonical"', html)
    url = canon.group(1).strip() if canon else ""
    if "?" in url or not url.startswith("https://decoflair.ro/blog"):
        if pid and pid.group(1) in OVERRIDE:
            url = OVERRIDE[pid.group(1)]
            warn.append(f"ID {pid.group(1)}: fără SEO URL în Journal → folosesc {url} (setează-l în admin!)")
        else:
            warn.append(f"SĂRIT {loc}: canonical invalid {url!r}"); continue
    if canon and canon.group(1) != canon.group(1).strip():
        warn.append(f"ID {pid.group(1) if pid else '-'}: SEO URL cu spațiu la final: {canon.group(1)!r}")
    title = re.search(r"<title>([^<]*)", html)
    rows.append((url, lastmod, "1.0" if url.rstrip("/") == "https://decoflair.ro/blog" else ("0.6" if not pid else "0.8")))

seen, body = set(), []
for url, lastmod, prio in rows:
    if url in seen: continue
    seen.add(url)
    lm = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
    body.append(f"  <url><loc>{escape(url)}</loc>{lm}<changefreq>weekly</changefreq><priority>{prio}</priority></url>")
OUT.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(body) + "\n</urlset>\n", encoding="utf-8")
print(f"OK {OUT.name}: {len(body)} adrese ({sum(1 for r in rows if '/blog/' in r[0])} sub /blog/)")
for w in warn: print("ATENȚIE:", w)
