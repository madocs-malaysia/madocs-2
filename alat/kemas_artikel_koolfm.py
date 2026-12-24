"""Kemas kini artikel Kool FM: versi lebih pendek, tebal/italik, butir senarai."""
import json
import re
from pathlib import Path

DATA = Path("/home/ubuntu/madocs-site/data")
SLUG = "2026-12-24-kool-fm-sunat-tradisional-moden"

BM = [
    "**Dr. Azfar Hakim**, Bendahari Kehormat *Malaysian Doctors of Circumcision Society* (MADOCS) dan Doktor "
    "Residen di *Rangkaian Klinik Sejahtera*, telah dijemput sebagai tetamu dalam segmen mingguan "
    "*Extra Kool Kesihatan* menerusi program *Pagi On Point* di Kool FM bersama penyampai radio Haiza dan Muaz.",

    "Bersempena musim cuti sekolah, perkongsian bertajuk *“Sunat Tradisional vs Moden”* ini membincangkan:",

    "• Sejarah dan evolusi berkhatan.",
    "• Perbezaan antara kaedah konvensional dan kaedah berbantu peranti seperti *clamp*, *ring* dan *stapler*.",
    "• Pemilihan kaedah berkhatan yang sesuai.",
    "• Minat terhadap amalan berkhatan dalam kalangan masyarakat bukan Islam atas faktor kesihatan.",
    "• Amalan berkhatan dalam kalangan dewasa.",

    "Perkongsian ini turut menekankan **lima aspek keselamatan** berkhatan, iaitu pesakit, kaedah, pengamal, "
    "fasiliti dan penjagaan selepas berkhatan yang sesuai. **Tiada satu kaedah yang terbaik untuk semua "
    "individu**, dan keselamatan pesakit harus sentiasa diutamakan.",

    "MADOCS mengalu-alukan kerjasama dengan pihak media dalam meningkatkan kesedaran masyarakat mengenai amalan "
    "berkhatan yang selamat.",

    "Terima kasih kepada para penyampai dan pihak produksi Kool FM atas jemputan serta peluang perkongsian ini.",
]

EN = [
    "**Dr. Azfar Hakim**, Honorary Treasurer of the *Malaysian Doctors of Circumcision Society* (MADOCS) and "
    "Resident Doctor at *Rangkaian Klinik Sejahtera*, was invited as a guest on *Extra Kool Kesihatan*, a weekly "
    "health segment within Kool FM's morning programme *Pagi On Point*, alongside radio presenters Haiza and Muaz.",

    "Held in conjunction with the school holiday season, the discussion entitled *“Traditional vs Modern "
    "Circumcision”* covered:",

    "• The history and evolution of circumcision.",
    "• Differences between conventional and device-assisted methods, including *clamps*, *rings* and *staplers*.",
    "• Selection of an appropriate circumcision method.",
    "• Interest in circumcision among non-Muslim communities for health-related reasons.",
    "• Circumcision among adults.",

    "The discussion also highlighted **five key aspects** of safe circumcision: right patient, right method, right "
    "practitioner, right facility and right aftercare. **No single method is best for everyone**, and patient "
    "safety should always be prioritised.",

    "MADOCS welcomes collaboration with the media in raising public awareness of safe circumcision practices.",

    "Our sincere appreciation to the presenters and production team at Kool FM for the invitation and opportunity "
    "to share our knowledge.",
]

RINGKAS_BM = ("Dr. Azfar Hakim di Kool FM membincangkan sunat tradisional dan moden dalam segmen "
              "*Extra Kool Kesihatan*, bersempena musim cuti sekolah.")
RINGKAS_EN = ("Dr. Azfar Hakim discusses traditional and modern circumcision on Kool FM's *Extra Kool "
              "Kesihatan* segment, in conjunction with the school holiday season.")


def ke_html(s: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)


def kepingan(html: str):
    """Teks antara teg sahaja (tak termasuk teg), mengikut urutan."""
    return [p.strip() for p in re.split(r"<[^>]+>", html) if p.strip()]


# --- kamus: pasangan kepingan BM -> EN
pasangan = {}
for bm, en in zip(BM, EN):
    hb, he = ke_html(bm), ke_html(en)
    kb, ke_ = kepingan(hb), kepingan(he)
    if len(kb) != len(ke_):
        print("! kepingan tidak sepadan:", len(kb), len(ke_), bm[:50])
        continue
    for a, b in zip(kb, ke_):
        # <li> tidak menyimpan "• " di hadapan, jadi kunci mesti tanpa penanda itu
        a = a[2:].strip() if a.startswith("• ") else a
        b = b[2:].strip() if b.startswith("• ") else b
        if a != b:
            pasangan[a] = b

T = DATA / "terjemahan.json"
kamus = json.loads(T.read_text(encoding="utf-8"))
kamus.update(pasangan)
kamus[RINGKAS_BM.replace("*", "")] = RINGKAS_EN.replace("*", "")
T.write_text(json.dumps(dict(sorted(kamus.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("pasangan kamus:", len(pasangan))

# --- data berita
P = DATA / "berita.json"
d = json.loads(P.read_text(encoding="utf-8"))
for b in d["berita"]:
    if b["slug"] == SLUG:
        b["kandungan"] = BM
        b["ringkas"] = RINGKAS_BM.replace("*", "")
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("artikel dikemas kini:", len(BM), "blok")
