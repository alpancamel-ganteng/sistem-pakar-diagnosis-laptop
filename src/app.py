"""Prototipe versi 2 (terminal). Jalankan: LLM_API_KEY=... python -m src.app"""
from .engine import PERTANYAAN, diagnosis
from .pipeline import ekstrak, jelaskan

def tanya_jawab(f):
    while True:
        j=input(PERTANYAAN[f]+" [ya/tidak/tidak tahu]: ").strip().lower().replace(" ","_")
        if j in ("ya","tidak","tidak_tahu"): return j

def main():
    print("Diagnosis awal kerusakan laptop. Jangan tulis data pribadi.")
    fakta=ekstrak(input("Keluhan: "))["fakta"]
    print("\nKonfirmasi fakta (Enter = benar; ketik ya / tidak / hapus untuk mengoreksi):")
    for k,v in list(fakta.items()):
        j=input(f"  {PERTANYAAN[k]} -> {v}: ").strip().lower()
        if j in ("ya","tidak"): fakta[k]=j
        elif j=="hapus": del fakta[k]
    jawaban={}
    def tanya(f):
        jawaban[f]=tanya_jawab(f); return jawaban[f]
    h=diagnosis(fakta,tanya)
    fakta.update({k:v for k,v in jawaban.items() if v!="tidak_tahu"})
    print("\n"+jelaskan(h,fakta)["final"])
    print("Aturan aktif:",", ".join(h.aturan_aktif) or "-","| pertanyaan:",len(h.pertanyaan))

if __name__=="__main__": main()
