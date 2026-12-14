"""Bina semula data/klinik.json: satu kad = satu ahli (bukan satu kad untuk
beberapa doktor yang berkongsi klinik).

Sumber:
  data/klinik.json            (alamat yang telah disahkan Doc)
  /home/ubuntu/madocs-admin/ahli-rasmi.json  (senarai rasmi ahli + no ahli)

Setiap ahli aktif menjadi satu entri; alamat diwarisi daripada klinik yang
sepadan. Ahli tanpa padanan kekal dengan nama tempat praktis sahaja.
"""
import json
import re
import unicodedata
from pathlib import Path

AKAR = Path("/home/ubuntu/madocs-site")
LAMA = AKAR / "data" / "klinik.json"
RASMI = Path("/home/ubuntu/madocs-admin/ahli-rasmi.json")
SIMPAN = AKAR / "data" / "klinik.json"
CADANGAN = Path("/home/ubuntu/madocs-admin/klinik-sebelum-pecah.json")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "")).lower()
    s = re.sub(r"\b(dr|mr|mej|dato|datuk|hj|hjh|bin|binti|a/l|a/p|b|ybhg)\b", " ", s)
    s = re.sub(r"[^a-z ]", " ", s)
    s = " ".join(t for t in s.split() if len(t) > 1)
    return re.sub(r"\s+", " ", s).strip()


def nama_paparan(nama: str) -> str:
    n = re.sub(r"\s+", " ", nama).strip()
    n = " ".join((t[0].upper() + t[1:]) if t and t[0].islower() else t for t in n.split(" "))
    n = re.sub(r"\ba/l\b", "A/L", n, flags=re.I)
    n = re.sub(r"\ba/p\b", "A/P", n, flags=re.I)
    n = re.sub(r"(?<=\s)[Bb]\.?(?=\s)", "Bin", n)      # "b" / "B." -> Bin
    n = re.sub(r"(?<=\s)[Bb][Tt]\.?(?=\s)", "Binti", n)  # "bt" -> Binti
    n = re.sub(r"\bbin\b", "Bin", n)
    n = re.sub(r"\bbinti\b", "Binti", n)
    if not n.lower().startswith("dr"):
        n = "Dr. " + n
    return n


NEGERI_PETA = {
    "JOHOR": "Johor", "KEDAH": "Kedah", "KELANTAN": "Kelantan", "MELAKA": "Melaka",
    "NEGERI SEMBILAN": "Negeri Sembilan", "PAHANG": "Pahang", "PERAK": "Perak",
    "PERLIS": "Perlis", "P.PINANG": "Pulau Pinang", "PPINANG": "Pulau Pinang",
    "PULAU PINANG": "Pulau Pinang", "SABAH": "Sabah", "SARAWAK": "Sarawak",
    "SELANGOR": "Selangor", "TERENGGANU": "Terengganu",
    "KUALA LUMPUR": "Wilayah Persekutuan Kuala Lumpur",
    "W.P. KUALA LUMPUR": "Wilayah Persekutuan Kuala Lumpur",
    "PUTRAJAYA": "Wilayah Persekutuan Putrajaya",
    "W.P. PUTRAJAYA": "Wilayah Persekutuan Putrajaya",
    "LABUAN": "Labuan",
}

# Sumber alamat + lencana: versi penuh 88 entri (sebelum dipecah)
ASAL = Path("/home/ubuntu/madocs-admin/klinik-asal.json")
lama = json.loads((ASAL if ASAL.exists() else LAMA).read_text(encoding="utf-8"))
lama_list = lama["klinik"]
ahli = json.loads(RASMI.read_text(encoding="utf-8"))
# Kes khas: penasihat utama kekal disenaraikan walaupun status "Inactive"
PAKSA_AKTIF = {"KDN1"}          # Dr (Mr) Mohd Tarmizi Bin Md Nor
aktif = [a for a in ahli
         if a["status"].lower().startswith("active") or a["no_ahli"].upper() in PAKSA_AKTIF]

# peta nama doktor -> entri klinik lama
peta, peta_norm = {}, {}
for k in lama_list:
    nama_utama = (k.get("doktor") or "")
    for d in (k.get("doktor_semua") or [nama_utama]):
        if d:
            peta[d] = k
            peta_norm[norm(d)] = k

# peta nama doktor -> lencana (jawatan/penasihat/trainer) daripada data lama
lencana = {}
for k in lama_list:
    nama_utama = norm(k.get("doktor", ""))
    milik = {f: k[f] for f in ("jawatan", "penasihat", "instructor") if k.get(f)}
    if milik and nama_utama:
        lencana[nama_utama] = milik

def cari_lencana(n: str) -> dict:
    if n in lencana:
        return lencana[n]
    if len(n.split()) >= 2:
        depan, belakang = n.split()[0], n.split()[-1]
        for pn, pl in lencana.items():
            if depan in pn and belakang in pn:
                return pl
    return {}

baharu, tanpa_alamat, tak_padan = [], 0, []
for a in aktif:
    n = norm(a["nama"])
    k = peta_norm.get(n)
    if not k and len(n.split()) >= 2:
        depan, belakang = n.split()[0], n.split()[-1]
        for pn, pk in peta_norm.items():
            if depan in pn and belakang in pn:
                k = pk
                break

    dr_asal = None
    if k:
        for d in (k.get("doktor_semua") or [k.get("doktor", "")]):
            if norm(d) == n:
                dr_asal = d
                break

    negeri = NEGERI_PETA.get(a["negeri"].upper(), a["negeri"].title() or "")
    entri = {
        "id": "",
        "doktor": dr_asal or nama_paparan(a["nama"]),
        "doktor_semua": [dr_asal or nama_paparan(a["nama"])],
        "no_ahli": a["no_ahli"],
        "klinik": (k or {}).get("klinik") or re.sub(r"\s+", " ", a["tempat"]).strip(),
        "negeri": (k or {}).get("negeri") or negeri,
        "jenis": (k or {}).get("jenis") or "",
        "alamat": (k or {}).get("alamat") or "",
        "poskod": (k or {}).get("poskod") or "",
        "bandar": (k or {}).get("bandar") or "",
        "daerah": (k or {}).get("daerah") or "",
        "kawasan": (k or {}).get("kawasan") or "",
        "alamat_ahli": bool((k or {}).get("alamat_ahli")),
        "status_alamat": (k or {}).get("status_alamat") or ("yakin" if k and k.get("alamat") else "tiada"),
        "nama_unik": True,
        "dikemas": "2026-12-15",
    }
    # Ahli bersekutu (AM): bukan doktor / belum disahkan MADOCS.
    # Negerinya jadi "Lain-lain", tiada nama klinik, tiada alamat/peta.
    if (a.get("jenis_ahli") or "").strip().upper() == "AM":
        entri["associate"] = True
        entri["negeri"] = "Lain-lain"
        entri["klinik"] = "Associate Member"
        entri["alamat"] = entri["poskod"] = entri["bandar"] = entri["daerah"] = ""
        entri["jenis"] = ""
        entri["alamat_ahli"] = False
        entri["status_alamat"] = "tiada"
        for f in ("jawatan", "penasihat", "instructor"):
            entri.pop(f, None)
    # lencana jawatan: cari pemilik asal mengikut nama (bukan lokasi klinik)
    for f, v in cari_lencana(n).items():
        entri[f] = v

    if not entri["alamat"]:
        tanpa_alamat += 1
        if not k:
            tak_padan.append(a["nama"])
    baharu.append(entri)

def kunci_negeri(e):
    n = (e.get("negeri") or "").lower().replace("wilayah persekutuan ", "")
    return ("zzz lain-lain" if n.startswith("lain") else n)


baharu.sort(key=lambda e: (
    1 if e.get("associate") else 0,          # ahli bersekutu di hujung sekali
    kunci_negeri(e),
    (e.get("klinik") or "").lower(),
    (e.get("doktor") or "").lower()))
for i, e in enumerate(baharu, start=1):
    e["id"] = "K%02d" % i

CADANGAN.write_text(LAMA.read_text(encoding="utf-8"), encoding="utf-8")
SIMPAN.write_text(json.dumps({"cara_edit": lama.get("cara_edit", ""), "sumber": lama.get("sumber", ""),
                              "jumlah": len(baharu), "klinik": baharu},
                             ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("ahli aktif:", len(aktif))
print("entri baharu:", len(baharu), "| tanpa alamat:", tanpa_alamat, "| tak padan:", len(tak_padan))
print("pendua no ahli:", len(baharu) - len({e["no_ahli"] for e in baharu}))
print("cadangan lama:", CADANGAN)
