"""Import balik XLSX yang Doc isi (medan berasingan) ke data/klinik.json.

Padanan guna lajur ID. Lajur yang dibaca:
    NAMA KLINIK (BETULKAN)  -> klinik   (jika kosong, guna NAMA KLINIK (SEKARANG))
    ALAMAT 1 + ALAMAT 2     -> alamat
    BANDAR                  -> bandar   (jika kosong, guna DAERAH)
    POSKOD                  -> poskod
    DAERAH                  -> daerah   (juga bandar untuk paparan)
    NEGERI                  -> negeri   (W.P. ... -> Wilayah Persekutuan ...)
"""
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

AKAR = Path("/home/ubuntu/madocs-site")
DATA = AKAR / "data" / "klinik.json"

sumber = Path(sys.argv[1])
ws = load_workbook(sumber, data_only=True)["Klinik Ahli"]

def teks(v):
    return "" if v is None else str(v).strip()

def kemas_negeri(n):
    n = teks(n)
    n = re.sub(r"^W\.?\s*P\.?\s*", "Wilayah Persekutuan ", n, flags=re.I)
    if n.lower().startswith("wilayah persekutuan"):
        return n
    return n

d = json.loads(DATA.read_text(encoding="utf-8"))
peta = {k.get("id"): k for k in d["klinik"]}
dikemas, dilangkau = 0, []

for baris in ws.iter_rows(min_row=2, values_only=True):
    kid = teks(baris[1])
    if not kid or kid not in peta:
        dilangkau.append(kid)
        continue
    k = peta[kid]
    nama_betul = teks(baris[4])
    nama_lama = teks(baris[3])
    a1, a2 = teks(baris[5]), teks(baris[6])
    bandar, poskod, daerah, negeri = teks(baris[7]), teks(baris[8]), teks(baris[9]), teks(baris[10])

    if nama_betul:
        k["klinik"] = nama_betul
    elif nama_lama:
        k["klinik"] = nama_lama

    alamat = ", ".join(x.strip(" ,") for x in (a1, a2) if x.strip(" ,"))
    if alamat and "belum disahkan" not in alamat.lower():
        k["alamat"] = alamat
        k["alamat_ahli"] = True
        k["status_alamat"] = "yakin"
        k["sebab_alamat"] = ""
        k["nama_unik"] = True
    if poskod:
        k["poskod"] = poskod
    if daerah or bandar:
        k["daerah"] = daerah or bandar
        k["bandar"] = bandar or daerah
    if negeri:
        k["negeri"] = kemas_negeri(negeri)
    k["dikemas"] = "2026-12-14"
    dikemas += 1

DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("dikemas:", dikemas, "| dilangkau:", dilangkau)
