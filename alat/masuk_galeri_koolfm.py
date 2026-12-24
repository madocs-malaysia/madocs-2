"""Masukkan gambar Kool FM ke dalam album galeri: assets/galeri/kool-fm-2026/."""
from pathlib import Path

from PIL import Image, ImageOps

AKAR = Path("/home/ubuntu/madocs-site/assets/galeri/kool-fm-2026")
AKAR.mkdir(parents=True, exist_ok=True)

ASAL = [
    ("/home/ubuntu/.hermes/profiles/madocs/cache/documents/native-inputs/6ce445982a61cdf9a85877b173fcb1fd651322c43f27dd0920e50679638c45d3/img_7c343cd4a1a8.jpg", "01.webp"),
    ("/home/ubuntu/.hermes/profiles/madocs/cache/documents/native-inputs/d9d460487020c6c0db7e28189abefa1e01226e547a0f3bc74582cdb25af3efb8/img_4dbc9f3b052d.jpg", "02.webp"),
]

for src, nama in ASAL:
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
    keluar = AKAR / nama
    im.save(keluar, "WEBP", quality=84, method=6)
    print(keluar.name, im.size, keluar.stat().st_size // 1024, "KB")
