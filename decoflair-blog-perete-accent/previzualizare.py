"""Construiește previzualizarea locală din aceleași fișiere folosite în Journal."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Perete accent în living cu chenare decorative"
content = (ROOT / "articol-opencart.html").read_text().replace(
    "/image/catalog/Blog/perete-accent/", "imagini/"
)
preview = f"""<!doctype html>
<html lang="ro">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{TITLE} | Deco&amp;Flair</title>
  <link rel="stylesheet" href="journal-custom.css">
  <style>
    body {{ margin: 0; background: #f0e7dc; color: #322821; }}
    main {{ max-width: 990px; margin: auto; padding: 14px; }}
    h1 {{ max-width: 20ch; margin: .46em 0; font: 400 clamp(2.15rem, 5vw, 4.2rem)/1.07 Georgia, serif; text-wrap: balance; }}
    .preview-header {{ max-width: 930px; margin: 0 auto; padding: clamp(14px, 3.8vw, 40px); box-sizing: border-box; background: #fbf7f0; border-top: 3px solid #693e30; }}
  </style>
</head>
<body>
<main>
  <header class="preview-header"><h1>{TITLE}</h1></header>
  {content}
</main>
<script src="journal-custom.js"></script>
</body>
</html>
"""
(ROOT / "previzualizare.html").write_text(preview)
