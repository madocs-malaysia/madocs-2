#!/usr/bin/env python3
"""Kemas poskod & negeri dalam data/klinik.json.

Dua masalah yang dibetulkan secara mekanikal (tiada tekaan):

1. Poskod 4 digit — digit sifar di depan hilang semasa import ("8000" sepatutnya "08000").
   Sifar ditambah hanya jika negeri yang terhasil sama dengan negeri tersenarai.
   Jika tidak sama, alamat itu diturunkan ke status "tiada" (tidak diterbitkan).
2. Poskod 5 digit yang negerinya bercanggah — negeri diambil daripada poskod
   (pemetaan poskod→negeri adalah tetap), dan sebabnya direkodkan.

Jalankan: python3 alat/kemas_poskod_klinik.py [--tulis]
Tanpa --tulis, hanya laporan.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "klinik.json"

# Poskod Malaysia: dua digit pertama menentukan negeri.
PETA = {
    "01": "Perlis", "02": "Perlis",
    "05": "Kedah", "06": "Kedah", "07": "Kedah", "08": "Kedah", "09": "Kedah",
    "10": "Pulau Pinang", "12": "Pulau Pinang", "14": "Pulau Pinang",
    "15": "Kelantan", "20": "Terengganu", "21": "Terengganu", "22": "Terengganu",
    "23": "Terengganu", "24": "Terengganu", "25": "Pahang", "26": "Pahang",
    "27": "Pahang", "28": "Pahang", "39": "Pahang",
    "30": "Perak", "31": "Perak", "32": "Perak", "33": "Perak", "34": "Perak",
    "35": "Perak", "36": "Perak", "45": "Perak",
    "40": "Selangor", "41": "Selangor", "42": "Selangor", "43": "Selangor",
    "44": "Selangor", "46": "Selangor", "47": "Selangor", "48": "Selangor",
    "60": "Selangor", "63": "Selangor", "64": "Selangor", "68": "Selangor",
    "50": "Kuala Lumpur", "51": "Kuala Lumpur", "52": "Kuala Lumpur",
    "53": "Kuala Lumpur", "56": "Kuala Lumpur", "57": "Kuala Lumpur",
    "58": "Kuala Lumpur", "59": "Kuala Lumpur",
    "62": "Putrajaya",
    "70": "Negeri Sembilan", "71": "Negeri Sembilan", "72": "Negeri Sembilan",
    "73": "Negeri Sembilan",
    "75": "Melaka", "76": "Melaka", "77": "Melaka", "78": "Melaka",
    "79": "Johor", "80": "Johor", "81": "Johor", "82": "Johor", "83": "Johor",
    "84": "Johor", "85": "Johor", "86": "Johor",
    "87": "Sabah", "88": "Sabah", "89": "Sabah", "90": "Sabah", "91": "Sabah",
    "93": "Sarawak", "94": "Sarawak", "95": "Sarawak", "96": "Sarawak",
    "97": "Sarawak", "98": "Sarawak",
}


def negeri_bagi(poskod: str) -> str | None:
    return PETA.get(poskod[:2]) if len(poskod) >= 2 else None


def main() -> int:
    tulis = "--tulis" in sys.argv
    d = json.loads(DATA.read_text(encoding="utf-8"))
    ubah = 0
    for k in d.get("klinik", []):
        pos = (k.get("poskod") or "").strip()
        negeri = (k.get("negeri") or "").strip()
        if not pos.isdigit():
            continue

        if len(pos) == 4:                      # sifar di depan hilang
            calon = "0" + pos
            if negeri_bagi(calon) == negeri:
                print("PAD %-38s %s -> %s" % (k["klinik"][:38], pos, calon))
                k["poskod"] = calon
                if k.get("sebab_alamat") == "Poskod tidak lengkap — alamat tidak dapat disahkan":
                    k["status_alamat"] = "yakin"
                    k["sebab_alamat"] = ""
                ubah += 1
            else:
                print("TURUN %-36s %s (%s) tidak lengkap" % (k["klinik"][:36], pos, negeri))
                if k.get("status_alamat") != "tiada":
                    k["status_alamat"] = "tiada"
                    k["sebab_alamat"] = "Poskod tidak lengkap — alamat tidak dapat disahkan"
                    ubah += 1
            continue

        if len(pos) == 5 and negeri_bagi(pos) and negeri_bagi(pos) != negeri:
            print("NEGERI %-34s %s: %s -> %s" % (k["klinik"][:34], pos, negeri, negeri_bagi(pos)))
            k["negeri"] = negeri_bagi(pos)
            ubah += 1

    print("perubahan:", ubah)
    if tulis and ubah:
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("ditulis:", DATA)
    elif ubah:
        print("(jalankan dengan --tulis untuk simpan)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
