"""Site-ul complet (site_complet.py) într-un singur fișier HTML, cu exportul lui Codex.

    python3 previzualizare/un_fisier.py <iesire>/dist <fisier.html>

Folosește export_demo.export() din decoflairhub-demo, nemodificat, cu directorul de build
schimbat; în fișierul rezultat schimbă doar textul benzii de sus.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "decoflairhub-demo"))
import export_demo  # noqa: E402


def main(dist, output):
    export_demo.DIST = Path(dist)
    output = Path(output)
    export_demo.export(output)
    html = output.read_text(encoding="utf-8")
    html = html.replace('notice.textContent = "Demo Deco&Flair Hub · Prețuri din catalogul de migrare"',
                        'notice.textContent = "Previzualizare decoflairhub.ro · coduri noi, imagini și prețuri propuse"', 1)
    html = html.replace("<title>Deco&amp;Flair Hub · Demo complet</title>",
                        "<title>decoflairhub.ro · site complet cu produsele noi</title>", 1)
    output.write_text(html, encoding="utf-8")
    print(f"{output}: {output.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
