"""Jana fail XLSX untuk Doc mengisi semula nama klinik + alamat secara manual."""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

AKAR = Path("/home/ubuntu/madocs-site")
KELUAR = Path("/home/ubuntu/madocs-admin/klinik-untuk-edit.xlsx")

rows = json.loads((AKAR / "data" / "klinik.json").read_text(encoding="utf-8"))["klinik"]

# Alamat seperti yang Dipaparkan di laman (termasuk poskod/bandar/negeri)
import html as _html
import re as _re

_paparan = {}
_htm = (AKAR / "klinik" / "index.html").read_text(encoding="utf-8")
for _kad in _re.findall(r'<article class="klinik"[^>]*>(.*?)</article>', _htm, _re.S):
    if "kad-tamat" in _kad[:60]:
        continue
    _nm = _re.search(r'<p class="klinik-nama">(.*?)</p>', _kad, _re.S)
    _al = _re.search(r'<p class="alamat">(.*?)</p>', _kad, _re.S)
    if _nm and _al:
        _paparan[_html.unescape(_re.sub(r"<[^>]+>", "", _nm.group(1))).strip()] = \
            _html.unescape(_re.sub(r"<[^>]+>", "", _al.group(1))).strip()
rows.sort(key=lambda k: (k.get("negeri") or "", (k.get("doktor") or "")))

wb = Workbook()
ws = wb.active
ws.title = "Klinik Ahli"
kepala = ["NO", "ID", "DOKTOR", "NAMA KLINIK (SEKARANG)", "ALAMAT SEPERTI DI LAMAN", "NEGERI",
          "NAMA KLINIK (BETULKAN)", "ALAMAT PENUH (BETULKAN)"]
ws.append(kepala)

maroon = PatternFill("solid", fgColor="5C0818")
for c in range(1, len(kepala) + 1):
    cell = ws.cell(row=1, column=c)
    cell.font = Font(bold=True, color="FFFFFF", size=11)
    cell.fill = maroon
    cell.alignment = Alignment(vertical="center", wrap_text=True)
ws.row_dimensions[1].height = 34

jalur = PatternFill("solid", fgColor="F7F1F2")
kuning = PatternFill("solid", fgColor="FFF9E3")
nipis = Side(style="thin", color="E3D6D9")

for i, k in enumerate(rows, start=1):
    dr = k.get("doktor_semua") or [k.get("doktor") or ""]
    ws.append([i, k.get("id", ""), " & ".join(x for x in dr if x),
               k.get("klinik", ""),
               _paparan.get((k.get("klinik") or "").upper(), (k.get("alamat") or "").strip()),
               (k.get("negeri") or "").strip().replace("Wilayah Persekutuan ", "W.P. "),
               "", ""])
    r = i + 1
    ws.row_dimensions[r].height = 42
    for c in range(1, len(kepala) + 1):
        cell = ws.cell(row=r, column=c)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.font = Font(size=11)
        cell.border = Border(bottom=nipis)
        if i % 2 == 0:
            cell.fill = jalur
    for c in (7, 8):
        ws.cell(row=r, column=c).fill = kuning

for col, w in {"A": 5, "B": 6, "C": 26, "D": 30, "E": 44, "F": 16, "G": 30, "H": 52}.items():
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"
ws.auto_filter.ref = "A1:H%d" % (len(rows) + 1)

n = wb.create_sheet("Nota")
nota = [
    ("Cara isi", "Isi dua lajur kuning sahaja: NAMA KLINIK (BETULKAN) dan ALAMAT PENUH (BETULKAN)."),
    ("Alamat penuh", "Tulis sekali jalan, contoh: 61, Jalan Setia Rawang 1, Taman Setia Rawang, 48000 Rawang, Selangor"),
    ("Kalau sudah betul", "Biarkan lajur kuning kosong — nama dan alamat sedia ada akan dikekalkan."),
    ("Jangan ubah", "Lajur NO, ID, DOKTOR dan NEGERI jangan diubah; ID digunakan untuk memadankan baris semula."),
    ("Negeri", "Wilayah Persekutuan Kuala Lumpur dipendekkan jadi W.P. Kuala Lumpur untuk jimat ruang."),
    ("Jumlah", "%d klinik ahli aktif." % len(rows)),
]
n.column_dimensions["A"].width = 22
n.column_dimensions["B"].width = 88
for i, (a, b) in enumerate(nota, start=1):
    n.cell(row=i, column=1, value=a).font = Font(bold=True, size=11, color="5C0818")
    c = n.cell(row=i, column=2, value=b)
    c.font = Font(size=11)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    n.row_dimensions[i].height = 30

wb.save(KELUAR)
print("fail:", KELUAR, KELUAR.stat().st_size, "bytes |", len(rows), "baris")
