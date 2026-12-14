"""Antarmuka terminal sederhana (tanpa LLM) untuk mencoba mesin inferensi.

Jalankan:  python -m src.cli
"""
from .engine import FAKTA, PERTANYAAN, ATURAN, diagnosis


def baca(prompt: str) -> str:
    while True:
        j = input(prompt + " [ya/tidak/tidak tahu]: ").strip().lower().replace(" ", "_")
        if j in ("ya", "tidak", "tidak_tahu"):
            return j
        print("  Jawab dengan: ya, tidak, atau tidak tahu.")


def main():
    print("Diagnosis awal kerusakan laptop (dugaan awal, bukan pengganti teknisi).")
    print("Fakta awal (kosongkan = belum diketahui). Jawab ya/tidak:")
    awal = {}
    for n in FAKTA:
        j = input(f"  {n} ({PERTANYAAN[n]}) [ya/tidak/Enter]: ").strip().lower()
        if j in ("ya", "tidak"):
            awal[n] = j
    hasil = diagnosis(awal, lambda f: baca(PERTANYAAN[f]))
    print()
    if hasil.status == "DIAGNOSIS":
        for k in hasil.aturan_dilaporkan:
            print(f"Dugaan {k}: {ATURAN[k]['kesimpulan']}")
        if set(hasil.aturan_aktif) != set(hasil.aturan_dilaporkan):
            print("(R4 dicatat sebagai akibat R1.)")
    else:
        print(f"Penyebab belum dapat ditentukan ({hasil.alasan_berhenti}).")
    print(f"Pertanyaan klarifikasi diajukan: {len(hasil.pertanyaan)}")


if __name__ == "__main__":
    main()
