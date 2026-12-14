"""Baca senarai rasmi ahli MADOCS (XLSX) -> JSON ringkas tanpa data peribadi.

Output: /home/ubuntu/madocs-admin/ahli-rasmi.json
Medan: nama, no_ahli, negeri, tempat, jenis_tempat, status, jenis_ahli
(IC, telefon, e-mel TIDAK diambil.)
"""
import json
import re
from pathlib import Path

from openpyxl import load_workbook

SUMBER = Path("/home/ubuntu/.hermes/profiles/madocs/cache/documents/native-inputs/"
              "ee2ae58384609e98f04d4ed3d9597b70f5ed5273f21f8bbeaac0a1027f9d906d/"
              "doc_8446833ffcc0_OFFICIAL LIST MADOCS MEMBERSHIP NUMBER.xlsx")
KELUAR = Path("/home/ubuntu/madocs-admin/ahli-rasmi.json")

ws = load_workbook(SUMBER, data_only=True)["SENARAI NAMA AHLI MADOCS"]

# Cari baris tajuk
tajuk_baris, kol = None, {}
for i, row in enumerate(ws.iter_rows(min_row=1, max_row=12, values_only=True), start=1):
    nilai = [str(c or "").strip().lower() for c in row]
    if "name (as per identification card)" in nilai:
        tajuk_baris = i
        for j, c in enumerate(nilai):
            if c == "state":
                kol["negeri"] = j
            elif c == "name (as per identification card)":
                kol["nama"] = j
            elif c == "membership number":
                kol["no_ahli"] = j
            elif c.startswith("place of practice") and "type" not in c:
                kol["tempat"] = j
            elif c.startswith("type place of practice"):
                kol["jenis_tempat"] = j
            elif c == "status membership":
                kol["status"] = j
            elif c == "type":
                kol["jenis_ahli"] = j
        break

print("baris tajuk:", tajuk_baris, "| lajur:", kol)

ahli = []
for row in ws.iter_rows(min_row=tajuk_baris + 1, values_only=True):
    def ambil(k):
        j = kol.get(k)
        if j is None or j >= len(row):
            return ""
        v = row[j]
        return "" if v is None else str(v).strip()

    nama = re.sub(r"\s+", " ", ambil("nama")).strip()
    no_ahli = ambil("no_ahli").upper()
    if not nama or nama.lower() in ("name (as per identification card)", "nan"):
        continue
    # Buang baris ringkasan di bawah jadual (tiada no ahli sah, nama ada digit)
    if not re.fullmatch(r"[A-Z]{2,4}\d+", no_ahli) or re.search(r"\d", nama):
        continue
    # buang gelaran dalam kurungan seperti "(Associate Member)"
    nama = re.sub(r"\([^)]*\)", "", nama).strip(" ,")
    ahli.append({
        "nama": nama,
        "no_ahli": ambil("no_ahli").upper(),
        "negeri": ambil("negeri").upper(),
        "tempat": ambil("tempat"),
        "jenis_tempat": ambil("jenis_tempat"),
        "status": ambil("status") or "Active",
        "jenis_ahli": ambil("jenis_ahli"),
    })

# buang pendua (nama + no ahli)
lihat, bersih = set(), []
for a in ahli:
    kunci = (a["nama"].lower(), a["no_ahli"])
    if kunci in lihat:
        continue
    lihat.add(kunci)
    bersih.append(a)

KELUAR.write_text(json.dumps(bersih, ensure_ascii=False, indent=1), encoding="utf-8")
print("jumlah ahli:", len(bersih))
aktif = [a for a in bersih if a["status"].lower().startswith("active")]
print("aktif:", len(aktif), "| tanpa no ahli:", sum(1 for a in bersih if not a["no_ahli"]))
print("contoh:", bersih[0])
