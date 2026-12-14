"""Pack the storefront into one shareable HTML document (requires Pillow)."""
import argparse
import base64
import gzip
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
import mimetypes
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urljoin, urlsplit

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def local_path(page, value):
    address = urlsplit(urljoin("https://demo.invalid/" + page, value))
    if address.hostname != "demo.invalid":
        return None
    return posixpath.normpath(unquote(address.path)).lstrip("/")


class References(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.files = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        refs = [values.get("src"), values.get("data-photo")]
        if tag == "link" and values.get("rel") == "stylesheet":
            refs.append(values.get("href"))
        for candidate in (values.get("srcset") or "").split(","):
            if candidate.strip():
                refs.append(candidate.split()[0])
        for ref in filter(None, refs):
            if path := local_path(self.path, ref):
                self.files.add(path)


def b64(data):
    return base64.b64encode(data).decode("ascii")


def preview_image(mime, data, limit, quality):
    with Image.open(io.BytesIO(data)) as original:
        image = ImageOps.exif_transpose(original)
        image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        image.save(output, "WEBP", quality=quality, method=3)
    return ("image/webp", output.getvalue()) if output.tell() < len(data) else (mime, data)


def resource(path):
    filename = DIST / path
    mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    data = filename.read_bytes()
    if path.startswith("assets/noel-marquet/"):
        mime, data = preview_image(mime, data, 580, 72)
    elif path.startswith("assets/editorial/") and mime in {"image/jpeg", "image/png", "image/webp"}:
        mime, data = preview_image(mime, data, 700, 73)
    elif mime == "image/jpeg":
        mime, data = preview_image(mime, data, 1080, 76)
    return [mime, b64(data)]


def catalog_media(html, resources):
    def inline_image(match):
        mime, encoded = match.groups()
        data = base64.b64decode(encoded)
        key = "catalog-2027/imagini/" + sha256(data).hexdigest()[:24]
        if key not in resources:
            mime, data = preview_image(mime, data, 650, 73)
            resources[key] = [mime, b64(data)]
        return f'src="/{key}"'

    return re.sub(r'src="data:(image/(?:jpeg|png|webp));base64,([^"]+)"', inline_image, html)


def export(output):
    pages, paths = {}, set()
    for file in sorted(DIST.rglob("*.html")):
        path = file.relative_to(DIST).as_posix()
        route = "/" + path.removesuffix("index.html") if path.endswith("index.html") else "/" + path
        html = file.read_text(encoding="utf-8")
        pages[route] = html
        references = References(path)
        references.feed(html)
        paths.update(references.files)
    if not {"/", "/categorii/", "/cauta-dupa-forma/", "/configuratoare/"} <= pages.keys():
        raise ValueError("Rulează build.py înainte de exportul complet.")
    for path in tuple(paths):
        if path.endswith(".css"):
            css = (DIST / path).read_text(encoding="utf-8")
            for match in re.finditer(r"""url\(\s*['"]?([^\s)'"]+)['"]?\s*\)""", css):
                if ref := local_path(path, match[1]):
                    paths.add(ref)
    paths.update(("date-proiecte.json", "assets/cerere-regular.ttf", "assets/jspdf.umd.min.js",
                  "catalog-2027/brosura.js"))
    missing = sorted(path for path in paths if not (DIST / path).is_file())
    if missing:
        raise ValueError("Resurse lipsă din build: " + ", ".join(missing))
    resources = {path: resource(path) for path in sorted(paths)}
    if "/catalog-2027/" in pages:
        pages["/catalog-2027/"] = catalog_media(pages["/catalog-2027/"], resources)
    payload = b64(gzip.compress(json.dumps({"pages": pages, "resources": resources},
                                          ensure_ascii=False, separators=(",", ":")).encode(), mtime=0))
    runtime = (ROOT / "offline-demo.js").read_text(encoding="utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        file.write("""<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Deco&amp;Flair Hub · Demo complet</title>
<style>
  body { margin: 0; background: #faf7f2; color: #23374b; font: 1rem/1.5 system-ui, sans-serif; }
  iframe { display: block; position: fixed; inset: 0; width: 100%; height: 100%; border: 0; }
  [hidden] { display: none; }
  #status { display: grid; min-height: 100dvh; place-items: center; padding-inline: 1rem; text-align: center; }
  #status[hidden] { display: none; }
</style>
</head>
<body>
<p id="status" role="status">Se deschide demo-ul Deco&amp;Flair Hub…</p>
<iframe id="storefront" title="Magazin Deco și Flair Hub" hidden></iframe>
<noscript><p>Activează JavaScript și deschide fișierul în browser pentru a testa demo-ul.</p></noscript>
<script id="bundle" type="application/octet-stream">""")
        file.write(payload)
        file.write("</script>\n<script>\n")
        file.write(runtime)
        file.write("\n</script>\n</body>\n</html>\n")
    print(f"{output}: {len(pages)} pagini, {len(resources)} resurse, {output.stat().st_size / 10**6:.1f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "livrare" / "DecoFlairHub-Demo-Complet.html")
    export(parser.parse_args().output)
