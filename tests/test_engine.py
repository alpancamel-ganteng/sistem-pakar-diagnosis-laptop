import json, unittest
from pathlib import Path
from src.engine import diagnosis
KASUS=json.loads((Path(__file__).parents[1]/"data/test_cases.json").read_text(encoding="utf-8"))
class Skenario(unittest.TestCase):
    def test_29_skenario(self):
        for c in KASUS:
            with self.subTest(c["id"]):
                h=diagnosis(c["fakta_dari_keluhan"],lambda f:c["kondisi_sebenarnya"][f]); a=c["acuan"]
                self.assertEqual((h.status,sorted(h.aturan_dilaporkan),len(h.pertanyaan),h.alasan_berhenti),
                  (a["status"],a["aturan_dilaporkan"],a["jumlah_pertanyaan"],a["alasan_berhenti"]))
                if a["pertanyaan_pertama"]: self.assertEqual(h.pertanyaan[0],a["pertanyaan_pertama"])
if __name__=="__main__": unittest.main()
