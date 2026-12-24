"""Tambah pos berita: Perkongsian MADOCS di Kool FM (24 Disember 2026)."""
import json
from pathlib import Path

DATA = Path("/home/ubuntu/madocs-site/data")
TERJEMAHAN = DATA / "terjemahan.json"

SLUG = "2026-12-24-kool-fm-sunat-tradisional-moden"

kandungan_bm = [
    "Dr. Azfar Hakim, Bendahari Kehormat Malaysian Doctors of Circumcision Society (MADOCS) dan Doktor Residen di Rangkaian Klinik Sejahtera, telah dijemput sebagai tetamu dalam segmen mingguan Extra Kool Sihat menerusi program Pagi On Point di Kool FM bersama penyampai radio Haiza dan Muaz bagi membincangkan topik “Sunat Tradisional & Moden”.",
    "Perkongsian ini diadakan bersempena musim cuti sekolah, yang lazimnya menjadi pilihan ibu bapa untuk membawa anak-anak menjalani prosedur berkhatan.",
    "Antara perkara yang dibincangkan termasuk:",
    "• Sejarah dan evolusi amalan berkhatan.",
    "• Perkembangan teknik dan peralatan berkhatan dari dahulu hingga kini.",
    "• Perbezaan antara kaedah konvensional dan kaedah berbantu peranti seperti clamp, ring dan stapler.",
    "• Pertimbangan dalam pemilihan kaedah dan perkhidmatan berkhatan yang sesuai.",
    "• Peningkatan minat terhadap amalan berkhatan dalam kalangan masyarakat bukan Islam atas faktor kesihatan.",
    "• Amalan berkhatan dalam kalangan lelaki dewasa.",
    "Perkongsian ini turut menekankan kepentingan keselamatan dalam setiap aspek berkhatan, merangkumi kesesuaian pesakit, pemilihan kaedah, kompetensi pengamal perubatan, kesesuaian fasiliti serta penjagaan selepas berkhatan.",
    "Antara mesej utama yang diketengahkan ialah tiada satu kaedah berkhatan yang terbaik untuk semua individu, dan keselamatan pesakit perlu menjadi keutamaan dalam setiap keputusan.",
    "MADOCS mengalu-alukan kerjasama bersama pihak media dalam usaha meningkatkan pengetahuan dan kesedaran masyarakat mengenai amalan berkhatan yang selamat.",
    "Setinggi-tinggi penghargaan kepada para penyampai dan pihak produksi Kool FM atas jemputan serta peluang perkongsian ini.",
    "Khatan Cara Selamat",
]

ringkas_bm = ("Dr. Azfar Hakim dijemput ke segmen Extra Kool Sihat di Kool FM bersama penyampai Haiza dan Muaz "
              "untuk membincangkan sunat tradisional dan moden, bersempena musim cuti sekolah.")

entri = {
    "slug": SLUG,
    "tajuk": "Sunat Tradisional & Moden: Perkongsian MADOCS di Kool FM",
    "tarikh": "2026-12-24",
    "kategori": "Media",
    "penulis": "Urusetia MADOCS",
    "tempat": "Studio Kool FM, Balai Berita, Bangsar",
    "ringkas": ringkas_bm,
    "kandungan": kandungan_bm,
    "gambar": "",
    "gambar_alt": "",
}

d = json.loads((DATA / "berita.json").read_text(encoding="utf-8"))
d["berita"] = [x for x in d["berita"] if x["slug"] != SLUG]
d["berita"].append(entri)
d["berita"].sort(key=lambda x: x.get("tarikh", ""), reverse=True)
(DATA / "berita.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("berita:", len(d["berita"]), "| teratas:", d["berita"][0]["slug"])

# --- terjemahan EN ---
en = {
    "Sunat Tradisional & Moden: Perkongsian MADOCS di Kool FM":
        "Traditional & Modern Circumcision: MADOCS on Kool FM",
    ringkas_bm:
        "Dr. Azfar Hakim was invited to the Extra Kool Sihat segment on Kool FM with presenters Haiza and Muaz "
        "to discuss traditional and modern circumcision, in conjunction with the school holiday season.",
    kandungan_bm[0]:
        "Dr. Azfar Hakim, Honorary Treasurer of the Malaysian Doctors of Circumcision Society (MADOCS) and Resident "
        "Doctor at Rangkaian Klinik Sejahtera, was invited as a guest on Extra Kool Sihat, a weekly health segment "
        "within Kool FM's morning programme Pagi On Point, alongside radio presenters Haiza and Muaz to discuss the "
        "topic of “Traditional & Modern Circumcision”.",
    kandungan_bm[1]:
        "The discussion was held in conjunction with the school holiday season, a period commonly chosen by parents "
        "for their children to undergo circumcision.",
    kandungan_bm[2]:
        "The discussion covered several aspects of circumcision, including:",
    "• Sejarah dan evolusi amalan berkhatan.":
        "• The history and evolution of circumcision practices.",
    "• Perkembangan teknik dan peralatan berkhatan dari dahulu hingga kini.":
        "• The development of circumcision techniques and instruments over time.",
    "• Perbezaan antara kaedah konvensional dan kaedah berbantu peranti seperti clamp, ring dan stapler.":
        "• Differences between conventional and device-assisted methods, including clamps, rings and staplers.",
    "• Pertimbangan dalam pemilihan kaedah dan perkhidmatan berkhatan yang sesuai.":
        "• Considerations when choosing an appropriate circumcision method and service.",
    "• Peningkatan minat terhadap amalan berkhatan dalam kalangan masyarakat bukan Islam atas faktor kesihatan.":
        "• Growing interest in circumcision among non-Muslim communities for health-related reasons.",
    "• Amalan berkhatan dalam kalangan lelaki dewasa.":
        "• Circumcision among adult males.",
    kandungan_bm[9]:
        "The discussion also emphasised the importance of safety throughout the circumcision process, encompassing "
        "patient suitability, method selection, practitioner competency, appropriate facilities and post-circumcision care.",
    kandungan_bm[10]:
        "A key message highlighted during the discussion was that no single circumcision method is best for everyone, "
        "and patient safety should remain the foremost consideration in every decision.",
    kandungan_bm[11]:
        "MADOCS welcomes opportunities to collaborate with the media in advancing public education and awareness of "
        "safe circumcision practices.",
    kandungan_bm[12]:
        "Our sincere appreciation to the presenters and production team at Kool FM for the invitation and opportunity "
        "to share our knowledge.",
    "Khatan Cara Selamat": "Khatan Cara Selamat",
    "Studio Kool FM, Balai Berita, Bangsar": "Kool FM Studio, Balai Berita, Bangsar",
    "Media": "Media",
}
t = json.loads(TERJEMAHAN.read_text(encoding="utf-8"))
t.update(en)
TERJEMAHAN.write_text(json.dumps(dict(sorted(t.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("terjemahan ditambah:", len(en))
