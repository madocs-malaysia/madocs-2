"""Jana XLSX untuk Doc mengisi semula klinik dengan medan berasingan:

    Alamat 1 | Alamat 2 | Bandar | Poskod | Daerah | Negeri

Lajur kuning = untuk diisi/dibetulkan. Lajur rujukan di hujung menunjukkan
alamat seperti yang sedang dipaparkan di laman.
"""
import html as H
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

AKAR = Path("/home/ubuntu/madocs-site")
KELUAR = Path("/home/ubuntu/madocs-admin/klinik-untuk-edit.xlsx")

rows = json.loads((AKAR / "data" / "klinik.json").read_text(encoding="utf-8"))["klinik"]

# --- alamat seperti yang dipaparkan di laman (rujukan) ---
paparan = {}
htm = (AKAR / "klinik" / "index.html").read_text(encoding="utf-8")
for kad in re.findall(r'<article class="klinik"[^>]*>(.*?)</article>', htm, re.S):
    if "kad-tamat" in kad[:60]:
        continue
    nm = re.search(r'<p class="klinik-nama">(.*?)</p>', kad, re.S)
    al = re.search(r'<p class="alamat">(.*?)</p>', kad, re.S)
    if nm and al:
        paparan[H.unescape(re.sub(r"<[^>]+>", "", nm.group(1))).strip()] = \
            H.unescape(re.sub(r"<[^>]+>", "", al.group(1))).strip()

NEGERI = ("johor", "kedah", "kelantan", "melaka", "negeri sembilan", "pahang", "perak",
          "perlis", "pulau pinang", "sabah", "sarawak", "selangor", "terengganu",
          "kuala lumpur", "putrajaya", "labuan", "wilayah persekutuan kuala lumpur",
          "wilayah persekutuan putrajaya")


def pecah_alamat(teks: str, poskod: str = "", bandar: str = "", negeri: str = ""):
    """Buang poskod/bandar/negeri di hujung teks; selebihnya jadi Alamat 1."""
    if not teks:
        return ""
    seg = [s.strip(" .") for s in teks.split(",") if s.strip(" .")]
    pos = (poskod or "").strip()
    ban = (bandar or "").strip().lower()
    while seg:
        asal = seg[-1]
        s = asal.strip().lower()
        if s in NEGERI or s == ban or s == pos:
            seg.pop()
            continue
        if pos and s.startswith(pos + " "):          # "83700 YONG PENG"
            baki = asal.strip()[len(pos):].strip(" ,")
            if baki.lower() == ban:                  # bandar sudah ada di lajur sendiri
                seg.pop()
            else:
                seg[-1] = baki
            continue
        break
    return ", ".join(seg)


def bersih_poskod(al1: str, pos: str, bandar: str) -> str:
    """Buang poskod (dan bandar berulang) yang masih tertinggal dalam Alamat 1."""
    pos = (pos or "").strip()
    if not al1 or not pos or pos not in al1:
        return al1
    hasil = []
    for s in [x.strip() for x in al1.split(",")]:
        if pos in s:
            kiri = s.split(pos)[0].strip(" ,")
            if kiri:
                hasil.append(kiri)
            continue
        hasil.append(s)
    while hasil and (bandar or "").strip() and hasil[-1].strip().lower() == bandar.strip().lower():
        hasil.pop()
    return ", ".join(hasil)


def _daerah(nilai: str) -> str:
    """Medan 'kawasan' kadang berisi nama jalan, bukan daerah — kosongkan."""
    t = (nilai or "").strip()
    if re.search(r"\b(jalan|jln|lorong|lot|no\.?|tingkat|blok|persiaran)\b", t, re.I) or re.search(r"\d", t):
        return ""
    return t


rows.sort(key=lambda k: (k.get("negeri") or "", (k.get("doktor") or "")))

wb = Workbook()
ws = wb.active
ws.title = "Klinik Ahli"

kepala = [
    ("NO", 5), ("ID", 6), ("DOKTOR", 24), ("NAMA KLINIK (SEKARANG)", 28),
    ("NAMA KLINIK (BETULKAN)", 26),
    ("ALAMAT 1", 34), ("ALAMAT 2", 24), ("BANDAR (CITY)", 18),
    ("POSKOD", 9), ("DAERAH (DISTRICT)", 18), ("NEGERI (STATE)", 18),
    ("ALAMAT DI LAMAN (RUJUKAN)", 46),
]
ws.append([c for c, _ in kepala])

maroon = PatternFill("solid", fgColor="5C0818")
kuning = PatternFill("solid", fgColor="FFF9E3")
jalur = PatternFill("solid", fgColor="F7F1F2")
nipis = Side(style="thin", color="E3D6D9")

for c in range(1, len(kepala) + 1):
    cell = ws.cell(row=1, column=c)
    cell.font = Font(bold=True, color="FFFFFF", size=11)
    cell.fill = maroon
    cell.alignment = Alignment(vertical="center", wrap_text=True)
ws.row_dimensions[1].height = 36

for i, k in enumerate(rows, start=1):
    dr = k.get("doktor_semua") or [k.get("doktor") or ""]
    nama = k.get("klinik", "")
    rujuk = paparan.get(nama.upper(), (k.get("alamat") or "").strip())
    al1 = pecah_alamat(rujuk, k.get("poskod", ""), k.get("bandar", ""), k.get("negeri", ""))
    al1 = bersih_poskod(al1, k.get("poskod", ""), k.get("bandar", ""))
    negeri = (k.get("negeri") or "").strip().replace("Wilayah Persekutuan ", "W.P. ")
    ws.append([i, k.get("id", ""), " & ".join(x for x in dr if x), nama, "",
               al1, "", (k.get("bandar") or "").strip(), k.get("poskod", ""),
               _daerah(k.get("kawasan") or ""), negeri, rujuk])
    r = i + 1
    ws.row_dimensions[r].height = 34
    for c in range(1, len(kepala) + 1):
        cell = ws.cell(row=r, column=c)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.font = Font(size=11)
        cell.border = Border(bottom=nipis)
        if i % 2 == 0:
            cell.fill = jalur
    for c in range(5, 12):          # lajur kuning: untuk diisi/dibetulkan
        ws.cell(row=r, column=c).fill = kuning
    ws.cell(row=r, column=12).font = Font(size=9, color="7A6A6D")

for idx, (_, w) in enumerate(kepala, start=1):
    ws.column_dimensions[ws.cell(row=1, column=idx).column_letter].width = w
ws.freeze_panes = "E2"
ws.auto_filter.ref = "A1:L%d" % (len(rows) + 1)

n = wb.create_sheet("Nota")
nota = [
    ("Medan", "Lajur kuning sahaja: NAMA KLINIK, ALAMAT 1, ALAMAT 2, BANDAR, POSKOD, DAERAH, NEGERI."),
    ("Alamat 1", "Nama bangunan / nombor rumah / jalan. Contoh: 61, Jalan Setia Rawang 1"),
    ("Alamat 2", "Taman / kawasan tambahan kalau ada. Contoh: Taman Setia Rawang"),
    ("Bandar", "Bandar atau pekan. Contoh: Rawang"),
    ("Poskod", "Lima digit. Contoh: 48000"),
    ("Daerah", "Daerah atau mukim kalau ada. Contoh: Muar, Kemaman. Biarkan kosong untuk W.P. Kuala Lumpur dan Putrajaya."),
    ("Negeri", "Contoh: Selangor. Untuk Kuala Lumpur tulis: W.P. Kuala Lumpur"),
    ("Kalau sudah betul", "Biarkan sahaja nilai sedia ada — tak perlu taip semula."),
    ("Jangan ubah", "NO, ID, DOKTOR dan lajur RUJUKAN jangan diubah; ID memadankan baris semasa import balik."),
    ("Jumlah", "%d klinik ahli aktif." % len(rows)),
]
n.column_dimensions["A"].width = 20
n.column_dimensions["B"].width = 92
for i, (a, b) in enumerate(nota, start=1):
    n.cell(row=i, column=1, value=a).font = Font(bold=True, size=11, color="5C0818")
    c = n.cell(row=i, column=2, value=b)
    c.font = Font(size=11)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    n.row_dimensions[i].height = 28

wb.save(KELUAR)
print("fail:", KELUAR, KELUAR.stat().st_size, "bytes |", len(rows), "baris x", len(kepala), "lajur")
