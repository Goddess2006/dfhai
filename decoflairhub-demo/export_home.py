"""Export the storefront homepage as one shareable HTML file."""
import base64
import mimetypes
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
DEMO = "https://decoflairhub-demo.nmcromania-5784.chatgpt.site/"


def data_url(relative):
    path = DIST / relative
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def export():
    page = (DIST / "index.html").read_text(encoding="utf-8")
    page = re.sub(r'href="([^"]+)"', lambda m: absolute_link(m[1]), page)
    css = (DIST / "store.css").read_text(encoding="utf-8")
    css = re.sub(r'url\("([^"]+)"\)', lambda m: f'url("{data_url(m[1])}")', css)
    page = page.replace(f'<link rel="stylesheet" href="{DEMO}store.css">', f"<style>\n{css}\n</style>")
    page = re.sub(r'<script src="([^"]+)" defer></script>',
                  lambda m: f'<script>document.addEventListener("DOMContentLoaded", () => {{\n'
                  + (DIST / m[1]).read_text(encoding="utf-8") + "\n});</script>", page)
    page = re.sub(r'\bsrc="(assets/[^"]+)"', lambda m: f'src="{data_url(m[1])}"', page)
    page = re.sub(r'\bsrcset="([^"]+)"', lambda m: f'srcset="{inline_srcset(m[1])}"', page)
    page = page.replace('Previzualizare magazin · Prețuri din catalogul de migrare',
                        'Previzualizare Deco&amp;Flair Hub · Linkurile deschid demo-ul online')
    output = ROOT / "livrare" / "DecoFlairHub-Homepage.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(page, encoding="utf-8")


def absolute_link(href):
    if href.startswith("#") or urlsplit(href).scheme:
        return f'href="{href}"'
    return f'href="{urljoin(DEMO, href)}"'


def inline_srcset(srcset):
    candidates = []
    for value in srcset.split(","):
        path, *descriptors = value.split()
        candidates.append(" ".join((data_url(path), *descriptors)))
    return ", ".join(candidates)


if __name__ == "__main__":
    export()
