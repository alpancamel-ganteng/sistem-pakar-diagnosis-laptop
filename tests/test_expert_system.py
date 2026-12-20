import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from expert_system import diagnose
class TestRules(unittest.TestCase):
 def check_rule(self,facts,rid):
  out=diagnose(facts); self.assertEqual(out["status"],"diagnosis_found"); self.assertIn(rid,[x["rule"] for x in out["diagnoses"]])
 def test_r1(self): self.check_rule({"daya_masuk":"tidak","lampu_indikator":"tidak"},"R1")
 def test_r2(self): self.check_rule({"daya_masuk":"ya","kipas_berputar":"ya","layar_tampil":"tidak"},"R2")
 def test_r3(self): self.check_rule({"laptop_panas":"ya","kipas_kencang":"ya","mati_mendadak":"ya"},"R3")
 def test_r4(self): self.check_rule({"charger_terpasang":"ya","baterai_tidak_bertambah":"ya"},"R4")
 def test_r5(self): self.check_rule({"laptop_mati_saat_charger_dicabut":"ya"},"R5")
 def test_r6(self): self.check_rule({"booting_berhasil":"ya","keyboard_bermasalah":"ya"},"R6")
 def test_clarification(self): self.assertEqual(diagnose({"daya_masuk":"ya","kipas_berputar":"ya"})["status"],"need_clarification")
 def test_unmapped(self): self.assertEqual(diagnose({"daya_masuk":"ya","lampu_indikator":"ya","kipas_berputar":"tidak","layar_tampil":"tidak",
 "laptop_panas":"tidak","kipas_kencang":"tidak","mati_mendadak":"tidak",
 "charger_terpasang":"tidak","baterai_tidak_bertambah":"tidak",
 "laptop_mati_saat_charger_dicabut":"tidak","booting_berhasil":"tidak",
 "keyboard_bermasalah":"tidak","touchpad_bermasalah":"tidak"})["status"],"not_mapped")
 def test_multiple(self): self.check_rule({"daya_masuk":"tidak","lampu_indikator":"tidak","laptop_mati_saat_charger_dicabut":"ya"},"R1")
if __name__=="__main__": unittest.main()
