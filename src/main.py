from expert_system import QUESTIONS, diagnose
import json
def main():
    print("SISTEM PAKAR DIAGNOSIS AWAL KERUSAKAN LAPTOP")
    facts={}
    for key,question in QUESTIONS.items():
        ans=input(question+" [ya/tidak/enter jika belum tahu]: ").strip()
        facts[key]=ans or None
        result=diagnose(facts)
        if result["status"]=="diagnosis_found": break
    print(json.dumps(diagnose(facts),indent=2,ensure_ascii=False))
    print("Catatan: hasil hanya dugaan awal, bukan pengganti teknisi.")
if __name__=="__main__": main()
