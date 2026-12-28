"""Mesin inferensi Forward Chaining (logika tiga nilai) - Milestone 2.

Mengikuti rancangan pada Dokumen M2 Bab 7 (7.1-7.4):
- Fakta bernilai "ya", "tidak", atau None (TIDAK DIKETAHUI).
- Status aturan: AKTIF, GUGUR, MENUNGGU.
- Pemilihan pertanyaan: (1) premis BELUM TAHU paling sedikit,
  (2) premis BENAR paling banyak, (3) nomor aturan terkecil.
- Berhenti: ada aturan AKTIF / semua GUGUR / tidak ada fakta yang bisa
  ditanyakan / batas pertanyaan tercapai.
- Meta-aturan M-1: bila R1 dan R4 sama-sama AKTIF, R4 dilaporkan sebagai akibat R1.
"""
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

BENAR, SALAH, BELUM_TAHU = "BENAR", "SALAH", "BELUM_TAHU"
AKTIF, GUGUR, MENUNGGU = "AKTIF", "GUGUR", "MENUNGGU"
BATAS_PERTANYAAN = 8

FAKTA = [
    "daya_masuk", "lampu_indikator", "kipas_berputar", "layar_tampil",
    "laptop_panas", "kipas_kencang", "mati_mendadak",
    "charger_terpasang", "baterai_tidak_bertambah",
    "laptop_mati_saat_charger_dicabut",
    "booting_berhasil", "keyboard_bermasalah", "touchpad_bermasalah",
]

# Templat pertanyaan klarifikasi (Tabel 4 pada dokumen M2)
PERTANYAAN = {
    "daya_masuk": "Apakah laptop menerima daya ketika adaptor dipasang?",
    "lampu_indikator": "Apakah lampu indikator daya atau charging menyala?",
    "kipas_berputar": "Apakah kipas laptop terdengar atau terasa berputar?",
    "layar_tampil": "Apakah tampilan muncul pada layar laptop?",
    "laptop_panas": "Apakah laptop terasa jauh lebih panas dari biasanya?",
    "kipas_kencang": "Apakah kipas berputar sangat kencang?",
    "mati_mendadak": "Apakah laptop mati sendiri secara tiba-tiba?",
    "charger_terpasang": "Apakah charger sedang terpasang?",
    "baterai_tidak_bertambah": "Apakah persentase baterai tidak bertambah saat diisi?",
    "laptop_mati_saat_charger_dicabut": "Apakah laptop langsung mati ketika charger dicabut?",
    "booting_berhasil": "Apakah laptop berhasil masuk ke sistem operasi?",
    "keyboard_bermasalah": "Apakah keyboard tidak berfungsi normal?",
    "touchpad_bermasalah": "Apakah touchpad tidak berfungsi normal?",
}

# Premis: (fakta, nilai_yang_disyaratkan) atau ("OR", [(fakta, nilai), ...]).
# "lampu_indikator = mati" pada M1 = jawaban "tidak" untuk "lampu menyala?".
ATURAN = {
    "R1": {"kesimpulan": "gangguan_adaptor_atau_jalur_daya",
           "premis": [("daya_masuk", "tidak"), ("lampu_indikator", "tidak")]},
    "R2": {"kesimpulan": "gangguan_tampilan_atau_RAM",
           "premis": [("daya_masuk", "ya"), ("kipas_berputar", "ya"), ("layar_tampil", "tidak")]},
    "R3": {"kesimpulan": "overheat_atau_ventilasi_terhambat",
           "premis": [("laptop_panas", "ya"), ("kipas_kencang", "ya"), ("mati_mendadak", "ya")]},
    "R4": {"kesimpulan": "gangguan_baterai_atau_sirkuit_charging",
           "premis": [("charger_terpasang", "ya"), ("baterai_tidak_bertambah", "ya")]},
    "R5": {"kesimpulan": "degradasi_baterai",
           "premis": [("laptop_mati_saat_charger_dicabut", "ya")]},
    "R6": {"kesimpulan": "gangguan_driver_atau_perangkat_input",
           "premis": [("booting_berhasil", "ya"),
                      ("OR", [("keyboard_bermasalah", "ya"), ("touchpad_bermasalah", "ya")])]},
}


def _nilai_literal(fakta: Dict[str, Optional[str]], nama: str, nilai: str) -> str:
    x = fakta.get(nama)
    if x is None:
        return BELUM_TAHU
    return BENAR if x == nilai else SALAH


def nilai_premis(premis, fakta) -> str:
    """Nilai satu premis tingkat atas (AND-term) dengan logika tiga nilai."""
    if premis[0] == "OR":
        hasil = [_nilai_literal(fakta, n, v) for n, v in premis[1]]
        if BENAR in hasil:
            return BENAR
        return BELUM_TAHU if BELUM_TAHU in hasil else SALAH
    return _nilai_literal(fakta, premis[0], premis[1])


def status_aturan(kode: str, fakta) -> str:
    nilai = [nilai_premis(p, fakta) for p in ATURAN[kode]["premis"]]
    if SALAH in nilai:
        return GUGUR
    return MENUNGGU if BELUM_TAHU in nilai else AKTIF


def _fakta_bisa_ditanya(premis, fakta, sudah_ditanya) -> List[str]:
    daftar = [n for n, _ in premis[1]] if premis[0] == "OR" else [premis[0]]
    return [n for n in daftar if fakta.get(n) is None and n not in sudah_ditanya]


def pilih_pertanyaan(fakta, sudah_ditanya) -> Optional[str]:
    """Pilih satu fakta untuk ditanyakan (Bab 7.4), atau None bila tidak ada."""
    kandidat = []
    for kode in ATURAN:
        if status_aturan(kode, fakta) != MENUNGGU:
            continue
        premis_tahu = [p for p in ATURAN[kode]["premis"] if nilai_premis(p, fakta) == BELUM_TAHU]
        if any(not _fakta_bisa_ditanya(p, fakta, sudah_ditanya) for p in premis_tahu):
            continue  # aturan buntu
        jumlah_benar = sum(1 for p in ATURAN[kode]["premis"] if nilai_premis(p, fakta) == BENAR)
        kandidat.append((len(premis_tahu), -jumlah_benar, kode, premis_tahu[0]))
    if not kandidat:
        return None
    kandidat.sort(key=lambda k: (k[0], k[1], k[2]))
    return _fakta_bisa_ditanya(kandidat[0][3], fakta, sudah_ditanya)[0]


@dataclass
class Hasil:
    status: str                      # "DIAGNOSIS" atau "TIDAK_DITENTUKAN"
    aturan_aktif: List[str] = field(default_factory=list)
    aturan_dilaporkan: List[str] = field(default_factory=list)
    alasan_berhenti: str = ""
    pertanyaan: List[str] = field(default_factory=list)


def diagnosis(fakta_awal: Dict[str, Optional[str]],
              tanya: Callable[[str], str],
              batas: int = BATAS_PERTANYAAN) -> Hasil:
    """Jalankan satu sesi diagnosis.

    fakta_awal : fakta hasil ekstraksi yang sudah dikonfirmasi pengguna.
    tanya      : fungsi(nama_fakta) -> "ya" | "tidak" | "tidak_tahu".
    """
    fakta = {n: fakta_awal.get(n) for n in FAKTA}
    ditanya: List[str] = []
    while True:
        status = {k: status_aturan(k, fakta) for k in ATURAN}
        aktif = [k for k in ATURAN if status[k] == AKTIF]
        if aktif:
            dilaporkan = [k for k in aktif if not (k == "R4" and "R1" in aktif)]  # M-1
            return Hasil("DIAGNOSIS", aktif, dilaporkan, "aturan terpenuhi", ditanya)
        f = pilih_pertanyaan(fakta, ditanya)
        if all(s == GUGUR for s in status.values()):
            return Hasil("TIDAK_DITENTUKAN", [], [], "semua aturan gugur", ditanya)
        if f is None:
            return Hasil("TIDAK_DITENTUKAN", [], [], "tidak ada fakta yang dapat ditanyakan", ditanya)
        if len(ditanya) >= batas:
            return Hasil("TIDAK_DITENTUKAN", [], [], "batas pertanyaan", ditanya)
        ditanya.append(f)
        jawaban = tanya(f)
        if jawaban in ("ya", "tidak"):
            fakta[f] = jawaban
