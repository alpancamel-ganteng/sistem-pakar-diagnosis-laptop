"""Uji mesin inferensi terhadap data/test_cases.json (29 skenario).

Jalankan dari akar repositori:  python -m tests.run_test_cases
"""
import json
import sys
from pathlib import Path

from src.engine import diagnosis

BERKAS = Path(__file__).resolve().parent.parent / "data" / "test_cases.json"


def main() -> int:
    kasus = json.loads(BERKAS.read_text(encoding="utf-8"))
    gagal = 0
    for c in kasus:
        acuan = c["hasil_acuan"]
        h = diagnosis(c["fakta_dari_keluhan"], lambda f: c["kondisi_sebenarnya"].get(f, "tidak_tahu"))
        ok = (h.status == acuan["status"]
              and sorted(h.aturan_dilaporkan) == sorted(acuan["aturan_dilaporkan"])
              and h.pertanyaan == acuan["urutan_pertanyaan"]
              and h.alasan_berhenti == acuan["alasan_berhenti"])
        print(("LULUS " if ok else "GAGAL ") + c["id"], h.status, h.aturan_dilaporkan, len(h.pertanyaan))
        gagal += 0 if ok else 1
    print(f"\n{len(kasus) - gagal}/{len(kasus)} skenario sesuai hasil acuan.")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
