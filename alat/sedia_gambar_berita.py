"""Sediakan gambar berita: saiz 1000px + 520px, webp, EXIF dibetulkan."""
import sys
from pathlib import Path

from PIL import Image, ImageOps

AKAR = Path("/home/ubuntu/madocs-site/assets")


def simpan(src: Path, nama: str, lebar_besar: int = 1000, lebar_kecil: int = 520) -> None:
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    for lebar, akhiran in ((lebar_besar, ""), (lebar_kecil, "-kecil")):
        if im.width > lebar:
            tinggi = round(im.height * lebar / im.width)
            kecil = im.resize((lebar, tinggi), Image.LANCZOS)
        else:
            kecil = im
        keluar = AKAR / ("%s%s.webp" % (nama, akhiran))
        kecil.save(keluar, "WEBP", quality=80, method=6)
        print("  ", keluar.name, kecil.size, keluar.stat().st_size // 1024, "KB")


pasangan = [
    (sys.argv[1], sys.argv[2]),
    (sys.argv[3], sys.argv[4]),
]
for src, nama in pasangan:
    print(src)
    simpan(Path(src), nama)
