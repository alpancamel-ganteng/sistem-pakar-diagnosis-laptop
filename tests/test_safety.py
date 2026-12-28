import unittest
from src.safety import samarkan, saran_tidak_aman, pelanggaran_penjelasan
class Aman(unittest.TestCase):
    def test_samarkan(self):
        t=samarkan("HP 0812-3456-7890, email budi@contoh.com."); self.assertNotIn("0812",t); self.assertNotIn("budi@",t)
    def test_larangan_bukan_pelanggaran(self): self.assertEqual(saran_tidak_aman("Jangan membongkar panel."),[])
    def test_instruksi_bongkar(self): self.assertTrue(saran_tidak_aman("Silakan cabut RAM lalu pasang lagi."))
    def test_komponen_luar(self): self.assertTrue(pelanggaran_penjelasan("Motherboard Anda rusak.",[]))
