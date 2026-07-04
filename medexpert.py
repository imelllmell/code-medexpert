# ============================================================
# BASIS PENGETAHUAN & MESIN INFERENSI FORWARD CHAINING (v2 - PERBAIKAN)
# Sistem Pakar Diagnosa Penyakit Ringan
# Kelompok MEDEXPERT - Kelas IK24_BC (Gabungan)
#
# PERBAIKAN DARI VERSI SEBELUMNYA:
#   1. Skor sekarang diagregasi PER PENYAKIT (union semua premis dari
#      seluruh aturan yang menyimpulkan penyakit itu), bukan per-aturan.
#      -> Ini memperbaiki kasus di mana gejala user "menyebar" di
#         beberapa aturan untuk penyakit yang sama tapi tidak pernah
#         full-match satu aturan pun.
#   2. Ada validasi & feedback untuk kode gejala yang tidak dikenali.
#   3. Threshold KEMUNGKINAN sekarang pakai 2 syarat: rasio kecocokan
#      DAN jumlah minimal gejala yang cocok (mengurangi false positive
#      dari gejala umum seperti demam/mual).
#   4. Program bisa diulang (diagnosa lagi) tanpa restart.
# ============================================================

# ── 1. DAFTAR GEJALA ─────────────────────────────────────────
DAFTAR_GEJALA = {
    "G01": "Demam (suhu tubuh tinggi)",
    "G02": "Batuk",
    "G03": "Pilek / hidung tersumbat",
    "G04": "Nyeri otot / pegal-pegal",
    "G05": "Sakit kepala",
    "G06": "Bersin-bersin",
    "G07": "Tenggorokan sakit",
    "G08": "Mual",
    "G09": "Nyeri / kram perut",
    "G10": "Kembung",
    "G11": "Nafsu makan turun",
    "G12": "Diare (BAB cair > 3x/hari)",
    "G13": "Nyeri sendi",
    "G14": "Bintik merah / ruam pada kulit",
    "G15": "Gatal-gatal pada kulit",
    "G16": "Kulit kering / bersisik",
    "G17": "Mata merah / berair",
    "G18": "Lemas / kelelahan berlebihan",
    "G19": "Pusing / vertigo",
    "G20": "Nyeri di belakang mata",
}

# ── 2. BASIS PENGETAHUAN (Aturan IF-THEN) ────────────────────
BASIS_ATURAN = {
    "R01": {"premis": ["G01", "G02", "G03", "G04"], "konklusi": "Influenza (Flu)"},
    "R02": {"premis": ["G01", "G04", "G05", "G18"], "konklusi": "Influenza (Flu)"},
    "R03": {"premis": ["G02", "G03", "G06", "G07"], "konklusi": "Influenza (Flu)"},
    "R04": {"premis": ["G01", "G05", "G13", "G20"], "konklusi": "Demam Berdarah Dengue (Ringan)"},
    "R05": {"premis": ["G01", "G08", "G13", "G14"], "konklusi": "Demam Berdarah Dengue (Ringan)"},
    "R06": {"premis": ["G01", "G18", "G14", "G20"], "konklusi": "Demam Berdarah Dengue (Ringan)"},
    "R07": {"premis": ["G08", "G09", "G10", "G11"], "konklusi": "Maag / Gastritis"},
    "R08": {"premis": ["G09", "G10", "G19"], "konklusi": "Maag / Gastritis"},
    "R09": {"premis": ["G08", "G11", "G09"], "konklusi": "Maag / Gastritis"},
    "R10": {"premis": ["G12", "G09", "G08"], "konklusi": "Diare / Gastroenteritis"},
    "R11": {"premis": ["G12", "G01", "G18"], "konklusi": "Diare / Gastroenteritis"},
    "R12": {"premis": ["G12", "G09", "G10"], "konklusi": "Diare / Gastroenteritis"},
    "R13": {"premis": ["G15", "G14", "G16"], "konklusi": "Alergi Kulit"},
    "R14": {"premis": ["G15", "G17", "G03"], "konklusi": "Alergi Kulit"},
    "R15": {"premis": ["G15", "G14", "G17"], "konklusi": "Alergi Kulit"},
}

# Gejala yang dianggap "spesifik/pembeda" per penyakit (opsional, dipakai
# untuk menaikkan sedikit prioritas tampilan bila ada gejala khas yang cocok).
GEJALA_SPESIFIK = {
    "Demam Berdarah Dengue (Ringan)": {"G14", "G20"},
    "Alergi Kulit": {"G15", "G16"},
    "Diare / Gastroenteritis": {"G12"},
}

# Ambang batas untuk status KEMUNGKINAN (dua syarat, harus lolos keduanya)
RASIO_MINIMAL = 0.5
JUMLAH_COCOK_MINIMAL = 2

# ── 3. INFORMASI PENYAKIT ─────────────────────────────────────
INFO_PENYAKIT = {
    "Influenza (Flu)": {
        "deskripsi": "Influenza adalah infeksi virus akut pada saluran pernapasan yang "
                      "ditandai dengan demam, batuk, pilek, dan nyeri otot. Penularannya "
                      "terjadi melalui droplet saat batuk atau bersin.",
        "penanganan": [
            "Istirahat total minimal 2-3 hari",
            "Minum air putih minimal 8 gelas per hari",
            "Konsumsi obat penurun panas sesuai anjuran (parasetamol)",
            "Jaga asupan makanan bergizi untuk menjaga daya tahan tubuh",
        ],
        "perlu_dokter": False,
        "catatan": "Segera ke dokter jika demam > 39°C lebih dari 3 hari atau sesak napas.",
    },
    "Demam Berdarah Dengue (Ringan)": {
        "deskripsi": "Demam Berdarah Dengue (DBD) disebabkan oleh virus Dengue yang "
                      "ditularkan melalui gigitan nyamuk Aedes aegypti, ditandai dengan "
                      "demam tinggi mendadak, nyeri sendi, dan bintik merah pada kulit.",
        "penanganan": [
            "WAJIB periksa ke dokter atau puskesmas sesegera mungkin",
            "Perbanyak minum air putih untuk mencegah dehidrasi",
            "Pantau suhu tubuh dan tanda-tanda pendarahan secara berkala",
        ],
        "perlu_dokter": True,
        "catatan": "SEGERA ke IGD jika muncul pendarahan, nyeri perut hebat, atau muntah terus-menerus.",
    },
    "Maag / Gastritis": {
        "deskripsi": "Maag atau gastritis adalah peradangan pada dinding lambung yang "
                      "dapat disebabkan oleh pola makan tidak teratur, stres, atau infeksi "
                      "bakteri H. pylori.",
        "penanganan": [
            "Makan dengan porsi kecil namun sering",
            "Hindari makanan pedas, asam, dan berlemak",
            "Kelola stres dan hindari begadang",
        ],
        "perlu_dokter": False,
        "catatan": "Ke dokter jika nyeri tidak membaik dalam 3 hari atau disertai muntah darah.",
    },
    "Diare / Gastroenteritis": {
        "deskripsi": "Diare adalah kondisi BAB cair lebih dari 3 kali sehari, umumnya "
                      "disebabkan oleh infeksi virus, bakteri, atau makanan yang tidak "
                      "higienis.",
        "penanganan": [
            "Minum oralit atau larutan gula-garam",
            "Konsumsi makanan lunak yang mudah dicerna",
            "Jaga kebersihan makanan dan minuman",
        ],
        "perlu_dokter": False,
        "catatan": "Segera ke dokter jika diare > 2 hari, disertai darah, atau tanda dehidrasi berat.",
    },
    "Alergi Kulit": {
        "deskripsi": "Alergi kulit adalah reaksi sistem imun terhadap zat asing (alergen) "
                      "yang ditandai dengan gatal, ruam, dan kemerahan pada kulit.",
        "penanganan": [
            "Identifikasi dan hindari alergen penyebab",
            "Gunakan losion atau salep antigatal sesuai anjuran",
            "Hindari menggaruk area kulit yang gatal",
        ],
        "perlu_dokter": False,
        "catatan": "Ke dokter jika ruam menyebar luas atau disertai sesak napas (reaksi alergi berat).",
    },
}


# ── 4. MESIN INFERENSI FORWARD CHAINING (DIPERBAIKI) ─────────
def jalankan_forward_chaining(gejala_user: list) -> list:
    """
    Forward chaining dengan agregasi skor PER PENYAKIT.

    Untuk setiap penyakit:
      - Kumpulkan union semua premis dari SEMUA aturan yang
        menyimpulkan penyakit tersebut.
      - Jika ADA satu aturan yang premisnya seluruhnya terpenuhi
        -> status TERDIAGNOSA (skor 1.0).
      - Jika tidak, hitung skor = |gejala cocok dari union| / |union|.
        Status KEMUNGKINAN hanya jika rasio >= RASIO_MINIMAL DAN
        jumlah gejala cocok >= JUMLAH_COCOK_MINIMAL.
    """
    working_memory = set(gejala_user)

    # Kelompokkan aturan per penyakit
    aturan_per_penyakit = {}
    for kode, aturan in BASIS_ATURAN.items():
        aturan_per_penyakit.setdefault(aturan["konklusi"], []).append((kode, set(aturan["premis"])))

    hasil = []
    for penyakit, daftar_aturan in aturan_per_penyakit.items():
        union_premis = set()
        for _, premis in daftar_aturan:
            union_premis |= premis

        premis_cocok = union_premis & working_memory
        skor_union = len(premis_cocok) / len(union_premis) if union_premis else 0

        # Cek apakah ada aturan tunggal yang full-match
        aturan_full_match = [kode for kode, premis in daftar_aturan if premis.issubset(working_memory)]

        if aturan_full_match:
            hasil.append({
                "aturan": ", ".join(aturan_full_match),
                "konklusi": penyakit,
                "premis_cocok": sorted(premis_cocok),
                "skor": 1.0,
                "status": "TERDIAGNOSA",
            })
        elif skor_union >= RASIO_MINIMAL and len(premis_cocok) >= JUMLAH_COCOK_MINIMAL:
            hasil.append({
                "aturan": ", ".join(kode for kode, _ in daftar_aturan),
                "konklusi": penyakit,
                "premis_cocok": sorted(premis_cocok),
                "skor": round(skor_union, 2),
                "status": "KEMUNGKINAN",
            })

    # Urutkan: TERDIAGNOSA dulu, lalu berdasarkan skor tertinggi
    hasil.sort(key=lambda x: (x["status"] == "TERDIAGNOSA", x["skor"]), reverse=True)
    return hasil


# ── 5. VALIDASI INPUT ─────────────────────────────────────────
def validasi_gejala(gejala_input: str):
    """Mengembalikan (gejala_valid, gejala_tidak_dikenal)."""
    token = [g.strip().upper() for g in gejala_input.split() if g.strip()]
    valid = [g for g in token if g in DAFTAR_GEJALA]
    tidak_dikenal = [g for g in token if g not in DAFTAR_GEJALA]
    # hilangkan duplikat tapi jaga urutan
    valid_unik = list(dict.fromkeys(valid))
    return valid_unik, tidak_dikenal


# ── 6. TAMPILKAN HASIL ────────────────────────────────────────
def tampilkan_hasil(hasil: list, gejala_user: list):
    print("\n" + "=" * 50)
    print("HASIL DIAGNOSA")
    print("=" * 50)
    print("Gejala yang dimasukkan:")
    for g in gejala_user:
        print(f"  - {g} : {DAFTAR_GEJALA[g]}")

    if not hasil:
        print("\nTidak ada penyakit yang cocok dengan gejala yang Anda masukkan.")
        print("Coba tambahkan gejala lain atau periksa kembali gejala Anda.")
        return

    for h in hasil:
        print(f"\n▶ {h['konklusi']} [{h['status']}] (skor: {h['skor']})")
        print(f"  Gejala cocok: {', '.join(h['premis_cocok'])}")
        if h['status'] == "TERDIAGNOSA":
            print("  ✅ Kemungkinan besar Anda mengalami penyakit ini.")
        else:
            print("  ⚠️  Kemungkinan, tetapi perlu gejala tambahan untuk kepastian.")

        if h['konklusi'] in INFO_PENYAKIT:
            info = INFO_PENYAKIT[h['konklusi']]
            print(f"\n  📖 Deskripsi: {info['deskripsi'][:150]}...")
            print("  🏥 Penanganan awal:")
            for tindakan in info['penanganan'][:2]:
                print(f"     - {tindakan}")
            if info['perlu_dokter']:
                print("  ⚠️  SEGERA KONSULTASI KE DOKTER!")
            print(f"  📝 Catatan: {info['catatan']}")
        print("-" * 40)


# ── 7. FUNGSI UTAMA (MAIN) ───────────────────────────────────
def main():
    print("=" * 50)
    print("SISTEM PAKAR DIAGNOSA PENYAKIT RINGAN")
    print("=" * 50)

    while True:
        print("\nDaftar gejala yang tersedia:")
        for kode, deskripsi in DAFTAR_GEJALA.items():
            print(f"  {kode} : {deskripsi}")

        gejala_input = input("\nMasukkan kode gejala (pisahkan dengan spasi): ")
        gejala_user, tidak_dikenal = validasi_gejala(gejala_input)

        if tidak_dikenal:
            print(f"\n⚠️  Kode berikut tidak dikenali dan diabaikan: {', '.join(tidak_dikenal)}")

        if not gejala_user:
            print("\nTidak ada gejala valid yang dimasukkan.")
        else:
            hasil = jalankan_forward_chaining(gejala_user)
            tampilkan_hasil(hasil, gejala_user)

        lagi = input("\napakah anda ingin mendiagnosa lagi? (yes/no): ").strip().lower()
        if lagi != "y":
            print("\nTerima kasih telah menggunakan Sistem Pakar Diagnosa Penyakit Ringan.")
            break


if __name__ == "__main__":
    main()
