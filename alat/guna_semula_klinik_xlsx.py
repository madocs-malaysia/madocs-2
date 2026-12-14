#!/usr/bin/env python3
"""Guna fail XLSX yang dikembalikan Doc: betulkan nama klinik + isi alamat.

Padanan dibuat melalui NAMA DOKTOR (bukan nama klinik, kerana Doc membetulkan ejaan
nama klinik). Jalankan tanpa argumen = laporan sahaja; dengan --tulis = simpan.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unicodedata

from openpyxl import load_workbook

ROOT = pathlib.Path("/home/ubuntu/madocs-site")
DATA = ROOT / "data" / "klinik.json"
XLSX = pathlib.Path("/home/ubuntu/.hermes/profiles/madocs/cache/documents/native-inputs/"
                    "2ceead100bfe025bda0c8d4779f9ef118341e941183334c84264036e6dade4ac/"
                    "doc_c0dcafeecc40_klinik-untuk-dilengkapi (2).xlsx")

NEGERI = ["WILAYAH PERSEKUTUAN KUALA LUMPUR", "WP KUALA LUMPUR", "KUALA LUMPUR",
          "WILAYAH PERSEKUTUAN PUTRAJAYA", "PUTRAJAYA", "WILAYAH PERSEKUTUAN LABUAN",
          "PULAU PINANG", "NEGERI SEMBILAN", "TERENGGANU", "KELANTAN", "SELANGOR",
          "PERAK", "PAHANG", "JOHOR", "KEDAH", "MELAKA", "PERLIS", "SABAH", "SARAWAK"]
CANON = {"WILAYAH PERSEKUTUAN KUALA LUMPUR": "Kuala Lumpur", "WP KUALA LUMPUR": "Kuala Lumpur",
         "WILAYAH PERSEKUTUAN PUTRAJAYA": "Putrajaya", "WILAYAH PERSEKUTUAN LABUAN": "Labuan"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def bersih_alamat(alamat: str, nama: str) -> str:
    """Buang baris nama klinik berulang, jadikan satu baris."""
    bahagian = [b.strip() for b in re.split(r"[\r\n]+", alamat) if b.strip()]
    if bahagian and norm(bahagian[0]) == norm(nama):
        bahagian = bahagian[1:]
    teks = ", ".join(bahagian)
    return re.sub(r"\s{2,}", " ", teks).strip().rstrip(",")


def poskod_dari(alamat: str) -> str | None:
    m = re.search(r"\b(\d{5})\b", alamat)
    return m.group(1) if m else None


def negeri_dari(alamat: str) -> str | None:
    atas = alamat.upper()
    for n in NEGERI:                       # paling spesifik dahulu
        if n in atas:
            return CANON.get(n, n.title())
    return None


def main() -> int:
    tulis = "--tulis" in sys.argv
    d = json.loads(DATA.read_text(encoding="utf-8"))
    ikut_doktor = {}
    for k in d["klinik"]:
        ikut_doktor.setdefault(norm(k.get("doktor", "")), []).append(k)

    wb = load_workbook(XLSX, data_only=True)
    nama_baru = alamat_baru = 0
    tak_jumpa = []
    for ws in wb:
        for r in ws.iter_rows(min_row=2, values_only=True):
            nama, doktor, negeri, alamat = r[1], r[2], r[3], r[6]
            calon = ikut_doktor.get(norm(doktor), [])
            if len(calon) != 1:
                tak_jumpa.append((nama, doktor, len(calon)))
                continue
            k = calon[0]
            _baru = re.sub(r"\s{2,}", " ", str(nama or "")).strip()
            if _baru and _baru != (k.get("klinik") or "").strip():
                print("NAMA  %-42s -> %s" % (k["klinik"][:42], nama.strip()))
                k["klinik"] = _baru
                nama_baru += 1
            if alamat and str(alamat).strip():
                a = bersih_alamat(str(alamat), k["klinik"])
                print("ALAMAT %-40s %s" % (k["klinik"][:40], a[:80]))
                k["alamat"] = a
                k["alamat_ahli"] = True
                k["status_alamat"] = "yakin"
                k["sebab_alamat"] = ""
                pos = poskod_dari(a)
                if pos:
                    k["poskod"] = pos
                ne = negeri_dari(a) or negeri
                if ne:
                    k["negeri"] = ne
                k["bandar"] = ""
                alamat_baru += 1

    print("\nnama dikemas kini: %d | alamat diisi: %d" % (nama_baru, alamat_baru))
    if tak_jumpa:
        print("TIDAK DIPADANKAN (%d):" % len(tak_jumpa))
        for n, dr, bil in tak_jumpa:
            print("   %-40s | %s | calon=%d" % (str(n)[:40], dr, bil))
    if tulis and (nama_baru or alamat_baru):
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("ditulis:", DATA)
    elif nama_baru or alamat_baru:
        print("(jalankan dengan --tulis untuk simpan)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
