"""Împachetează build-ul complet (site_complet.py) ca artifact cu mai multe fișiere.

Același principiu ca export_demo.py al lui Codex (paginile se deschid într-un iframe, din
index.html), dar resursele rămân fișiere separate, încărcate doar când pagina le cere:
  index.html          runtime + lista rutelor
  pagini/N.json       paginile HTML, în bucăți de ~6 MB
  img/N.json          imaginile (base64), grupate pe pagina de categorie care le afișează, ~3,5 MB/pachet
  s/<cale>            CSS, JS, fonturi și date

    python3 previzualizare/impacheteaza.py <dist> <iesire>
"""
import base64
import io
import json
import mimetypes
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
CHUNK = 6_000_000
PACK = 3_500_000
IMAGES = (".jpg", ".jpeg", ".png", ".webp", ".svg", ".gif")


def shrink(src, dest):
    data = src.read_bytes()
    if src.suffix.lower() in (".jpg", ".jpeg", ".png") and len(data) > 150_000:
        try:
            with Image.open(io.BytesIO(data)) as im:
                im = ImageOps.exif_transpose(im)
                limit = 700 if "noel-marquet" in src.parts else 1080
                im.thumbnail((limit, limit))
                out = io.BytesIO()
                if src.suffix.lower() == ".png" and im.mode in ("RGBA", "LA", "P"):
                    im.save(out, "PNG", optimize=True)
                else:
                    im.convert("RGB").save(out, "JPEG", quality=76, optimize=True, progressive=True)
                if out.tell() < len(data):
                    data = out.getvalue()
        except Exception:
            pass
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def main(dist, out):
    dist, out = Path(dist), Path(out)
    if out.exists():
        shutil.rmtree(out)
    pages, files, images = {}, [], {}
    for f in sorted(dist.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(dist).as_posix()
        if f.suffix == ".html":
            route = "/" + rel.removesuffix("index.html")
            pages[route] = f.read_text(encoding="utf-8")
        elif f.suffix.lower() in (".pdf", ".zip", ".gz", ".csv", ".xml", ".txt") or rel.startswith("."):
            continue
        elif f.suffix.lower() in IMAGES:
            images[rel] = f
        else:
            shrink(f, out / "s" / rel)
            files.append(rel)
    if "/" not in pages:
        raise ValueError("Lipsește pagina principală: rulează site_complet.py.")
    # fiecare imagine merge în grupul paginii (non-produs) care afișează cele mai multe imagini
    sys.path.insert(0, str(HERE.parent.parent / "decoflairhub-demo"))
    from export_demo import References
    refs, weight = {}, {}
    for route, html in pages.items():
        r = References(route.lstrip("/") + ("index.html" if route.endswith("/") else ""))
        r.feed(html)
        keys = {k for k in r.files if k in images}
        refs[route] = keys
        weight[route] = len(keys) if not route.startswith("/produse/") and route not in ("/catalog/",) else 0
    group = {}
    for route in sorted(refs, key=lambda r: (-weight[r], r)):
        for k in refs[route]:
            group.setdefault(k, route)
    packs, pack_of, cur_p, size_p = [], {}, {}, 0
    for k in sorted(images, key=lambda k: (group.get(k, "~"), k)):
        f = images[k]
        tmpf = out / "_tmp" / k
        shrink(f, tmpf)
        data = tmpf.read_bytes()
        mime = mimetypes.guess_type(k)[0] or "application/octet-stream"
        if size_p + len(data) > PACK and cur_p:
            packs.append(cur_p)
            cur_p, size_p = {}, 0
        cur_p[k] = [mime, base64.b64encode(data).decode()]
        size_p += len(data)
        pack_of[k] = len(packs)
    packs.append(cur_p)
    shutil.rmtree(out / "_tmp", ignore_errors=True)
    (out / "img").mkdir(parents=True)
    for i, p in enumerate(packs):
        (out / "img" / f"{i}.json").write_text(json.dumps(p, separators=(",", ":")))
    chunks, cur, size, where = [], {}, 0, {}
    for route in sorted(pages, key=lambda r: (r.count("/"), r)):
        if size > CHUNK:
            chunks.append(cur)
            cur, size = {}, 0
        cur[route] = pages[route]
        size += len(pages[route].encode())
        where[route] = len(chunks)
    chunks.append(cur)
    (out / "pagini").mkdir(parents=True)
    for i, c in enumerate(chunks):
        (out / "pagini" / f"{i}.json").write_text(json.dumps(c, ensure_ascii=False, separators=(",", ":")))
    runtime = (HERE / "runtime.js").read_text(encoding="utf-8")
    manifest = json.dumps({"where": where, "files": files, "packs": pack_of}, ensure_ascii=False, separators=(",", ":"))
    (out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>decoflairhub.ro — site complet cu produsele noi</title>
<meta name="claude:search" content="Previzualizarea completă a magazinului decoflairhub.ro: pagina principală, categoriile, configuratoarele, necesarul de materiale și fișele tuturor profilelor decorative pe codurile noi, cu imagini și prețuri propuse. Se navighează ca pe un magazin online în tonuri de hârtie, măsliniu și auriu.">
<meta name="robots" content="noindex, nofollow">
<style>
  html, body {{ margin: 0; height: 100%; background: #faf7f2; color: #23374b; font: 1rem/1.5 system-ui, sans-serif; }}
  iframe {{ display: block; position: fixed; inset: 0; width: 100%; height: 100%; border: 0; background: #faf7f2; }}
  [hidden] {{ display: none !important; }}
  #status {{ display: grid; min-height: 100dvh; place-items: center; padding-inline: 1rem; text-align: center; margin: 0; }}
</style>
</head>
<body>
<p id="status" role="status">Se deschide decoflairhub.ro…</p>
<iframe id="storefront" title="Magazin Deco și Flair Hub" hidden></iframe>
<script id="manifest" type="application/json">{manifest.replace("</", "<\\/")}</script>
<script>
{runtime}
</script>
</body>
</html>
""", encoding="utf-8")
    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(pages)} pagini în {len(chunks)} bucăți, {len(pack_of)} imagini în {len(packs)} pachete, {len(files)} fișiere, {total / 1e6:.1f} MB → {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
