"""Produce the Hub journal payload and a local preview using the shared image set."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from shutil import copyfile

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "decoflair-blog-amenajari-2027" / "imagini"
DOMAIN = "https://decoflairhub.ro"
SLUG = "amenajari-interioare-2027-apartament"
ASSET_PATH = f"/blog-data/{SLUG}/"
COVER = "amenajari-interioare-2027-apartament.jpg"
TITLE = "Amenajare apartament în 2027: plan pe camere și finisaje"
INTRO = (
    "Ghid de amenajări interioare pentru 2027, cu un exemplu de apartament de 50 mp, "
    "culori calde, iluminat, profile decorative și idei pe camere."
)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build(output, current_index):
    data_dir = output / "blog-data"
    image_dir = data_dir / SLUG
    image_dir.mkdir(parents=True, exist_ok=True)
    body = (HERE / "articol.html").read_text(encoding="utf-8")
    css = (HERE / "articol.css").read_text(encoding="utf-8")
    images = sorted(set(re.findall(r'src="' + ASSET_PATH + r'([^"/]+)"', body)))
    for name in images:
        source = HERE / name if name == "produs-wave.webp" else ORIGINAL / name
        copyfile(source, image_dir / name)

    entry = {
        "slug": SLUG,
        "title": TITLE,
        "intro": INTRO,
        "author": "Deco & Flair Hub",
        "category": "Amenajări interioare",
        "date": "",
        "image": ASSET_PATH + COVER,
    }
    write_json(data_dir / f"{SLUG}.json", {**entry, "html": f"<style>\n{css}</style>\n{body}"})
    write_json(output / "intrare-index.json", entry)
    if current_index:
        index = json.loads(current_index.read_text(encoding="utf-8"))
        index["posts"] = [entry, *(post for post in index["posts"] if post["slug"] != SLUG)]
        write_json(data_dir / "index.json", index)

    preview = body.replace(ASSET_PATH, f"blog-data/{SLUG}/")
    preview = re.sub(r'href="/(?!/)', f'href="{DOMAIN}/', preview)
    (output / "previzualizare.html").write_text(
        f'''<!doctype html>
<html lang="ro">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(TITLE)} | Deco &amp; Flair Hub</title>
  <meta name="description" content="{escape(INTRO)}">
  <style>
    body {{ margin: 0; background: #f2ebe5; color: #3a2f2c; }}
    main {{ max-width: 930px; margin: auto; padding: 14px; }}
    header {{ padding: clamp(14px, 3.8vw, 40px); background: #faf7f2; border-top: 3px solid #58403c; }}
    header p {{ margin: 0 0 .7em; color: #58403c; font: 600 1rem system-ui; }}
    h1 {{ max-width: 23ch; margin: 0; font: 400 clamp(2.15rem, 5vw, 4.2rem)/1.07 Georgia, serif; text-wrap: balance; }}
{css}
  </style>
</head>
<body>
<main>
<header><p>Deco &amp; Flair Hub</p><h1>{escape(TITLE)}</h1></header>
{preview}
</main>
</body>
</html>
''', encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--index", type=Path, help="Indexul Hub curent, pentru îmbinare la publicare")
    args = parser.parse_args()
    build(args.output, args.index)
