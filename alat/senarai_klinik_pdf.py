#!/usr/bin/env python3
"""Hasilkan PDF senarai klinik yang perlu dilengkapi alamatnya."""
import html
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/home/ubuntu/madocs-site")
D = json.loads((ROOT / "data" / "klinik.json").read_text(encoding="utf-8"))
KL = D["klinik"]


def sumber(k):
    if k.get("alamat_ahli"):
        return "Borang ahli"
    if k.get("status_alamat") == "yakin":
        return "Padanan KKM"
    return "Tiada"


perlu = [k for k in KL if sumber(k) == "Tiada"]
sahkan = [k for k in KL if sumber(k) == "Padanan KKM"]


def baris_untuk(baris, mod="perlu"):
    out = []
    for i, k in enumerate(baris, 1):
        if mod == "sahkan":
            ket = "<span class='al'>%s</span>" % html.escape((k.get("alamat") or "").strip() or "—")
        else:
            ket = html.escape(k.get("sebab_alamat") or "Tiada dalam daftar")
        out.append(
            "<tr><td class='n'>%d</td><td><b>%s</b><br><span class='dr'>%s</span></td>"
            "<td>%s</td><td class='ket'>%s</td></tr>"
            % (i, html.escape(k.get("klinik", "")), html.escape(k.get("doktor", "")),
               html.escape(k.get("negeri") or ""), ket)
        )
    return "".join(out)


HTML = """<!doctype html><html lang="ms"><head><meta charset="utf-8"><style>
@page { size: A4; margin: 16mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #2c1015; font-size: 10.5pt; }
h1 { font-size: 17pt; margin: 0 0 4px; color: #8a0b22; }
p.sub { margin: 0 0 14px; color: #6b4a51; font-size: 9.5pt; }
h2 { font-size: 12pt; margin: 18px 0 8px; padding-bottom: 5px; border-bottom: 1.5px solid #e4d2d6; color: #5c0818; }
table { width: 100%%; border-collapse: collapse; }
th { text-align: left; font-size: 8.5pt; text-transform: uppercase; letter-spacing: .04em;
     color: #6b4a51; border-bottom: 1px solid #d9c7cb; padding: 4px 6px; }
td { padding: 6px; border-bottom: 1px solid #f0e4e6; vertical-align: top; font-size: 9.5pt; }
td.n { width: 22px; color: #a97680; }
.dr { color: #6b4a51; font-size: 9pt; }
.ket { color: #7a5a60; font-size: 8.5pt; }
tr { page-break-inside: avoid; }
</style></head><body>
<h1>Klinik yang alamatnya perlu dilengkapkan</h1>
<p class="sub">Senarai ahli aktif MADOCS. Alamat yang dipaparkan di laman hanya yang datang daripada borang keahlian ahli
atau padanan yakin dengan senarai fasiliti KKM. Senarai di bawah ialah yang belum ada apa-apa.</p>

<h2>1. Tiada alamat — perlu diisi (%d)</h2>
<table><thead><tr><th></th><th>Klinik / Doktor</th><th>Negeri</th><th>Catatan</th></tr></thead>
<tbody>%s</tbody></table>

<h2>2. Alamat daripada padanan KKM — sila sahkan (%d)</h2>
<p class="sub">Alamat ini dipaparkan di laman sekarang, tetapi ia bukan daripada borang ahli.
Sila sahkan atau betulkan.</p>
<table><thead><tr><th></th><th>Klinik / Doktor</th><th>Negeri</th><th>Alamat sekarang</th></tr></thead>
<tbody>%s</tbody></table>
</body></html>""" % (len(perlu), baris_untuk(perlu, "perlu"), len(sahkan), baris_untuk(sahkan, "sahkan"))

out_html = pathlib.Path("/home/ubuntu/.hermes/profiles/madocs/cache/scratch/klinik-senarai.html")
out_html.write_text(HTML, encoding="utf-8")
print(out_html)
