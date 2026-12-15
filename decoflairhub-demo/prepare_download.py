"""Generate the public download route for the standalone demo."""
import argparse
import gzip
from hashlib import sha256
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "livrare" / "DecoFlairHub-Demo-Complet.html"


def prepare(dist):
    size = SOURCE.stat().st_size
    with SOURCE.open("rb") as stream:
        if b'content="noindex, nofollow"' not in stream.read(1024):
            raise ValueError("Fișierul HTML trebuie să conțină noindex.")
        stream.seek(0)
        digest = sha256()
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    route = dist / "descarca-demo"
    route.mkdir(parents=True, exist_ok=True)
    name = f"demo-{digest.hexdigest()[:16]}.bin"
    with SOURCE.open("rb") as source, (route / name).open("wb") as target:
        with gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as compressed:
            shutil.copyfileobj(source, compressed)
    page = (ROOT / "download_page.html").read_text(encoding="utf-8")
    page = page.replace("__PACKAGE__", name).replace("__BYTES__", str(size))
    page = page.replace("__SIZE__", f"{size / 1_000_000:.1f}".replace(".", ","))
    (route / "index.html").write_text(page, encoding="utf-8")
    print(f"{route} · HTML {size:,} bytes · SHA-256 {digest.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    prepare(parser.parse_args().dist)
