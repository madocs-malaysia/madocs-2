#!/usr/bin/env python3
"""Jana senarai klinik yang alamatnya perlu dilengkapkan / disahkan.

Output: /home/ubuntu/klinik-untuk-dilengkapi.xlsx
  Sheet 1 "Perlu alamat"        — tiada alamat sama sekali (isi sendiri)
  Sheet 2 "Sila sahkan (KKM)"   — alamat daripada padanan nama KKM, bukan borang ahli
"""
import json
import pathlib

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path("/home/ubuntu/madocs-site")
D = json.loads((ROOT / "data" / "klinik.json").read_text(encoding="utf-8"))
KL = D["klinik"]

TAJUK = ["ID", "Nama klinik", "Doktor", "Negeri", "Alamat dalam daftar (rujukan)",
         "Alamat betul (isi di sini)", "Catatan"]
LEBAR = [7, 40, 30, 16, 46, 50, 40]


def sumber(k):
    if k.get("alamat_ahli"):
        return "Borang ahli"
    if k.get("status_alamat") == "yakin":
        return "Padanan KKM"
    return "Tiada"


def tulis(ws, baris):
    ws.append(TAJUK)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="8A0B22")
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for k in baris:
        ws.append([k.get("id", ""), k.get("klinik", ""), k.get("doktor", ""), k.get("negeri", ""),
                   (k.get("alamat") or "").strip(), "", k.get("sebab_alamat") or ""])
    sempadan = Border(*[Side(style="thin", color="D9C7CB")] * 4)
    isi_al = PatternFill("solid", fgColor="FFF6E5")
    for r in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for c in r:
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = sempadan
        r[0].font = Font(bold=True, color="8A0B22")   # ID — jangan ubah
        r[1].font = Font(bold=True)                    # nama klinik — boleh ubah
        r[5].fill = isi_al                             # ruang alamat
    for i, w in enumerate(LEBAR, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    ws.row_dimensions[1].height = 32
    ws.auto_filter.ref = ws.dimensions


def main() -> int:
    perlu = [k for k in KL if sumber(k) == "Tiada"]
    sahkan = [k for k in KL if sumber(k) == "Padanan KKM"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Perlu alamat"
    tulis(ws, perlu)
    tulis(wb.create_sheet("Sila sahkan (KKM)"), sahkan)
    out = pathlib.Path("/home/ubuntu/klinik-untuk-dilengkapi.xlsx")
    wb.save(out)
    print("perlu alamat:", len(perlu), "| sila sahkan:", len(sahkan))
    print("disimpan:", out, round(out.stat().st_size / 1024, 1), "KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
