RULES = [
("R1", {"daya_masuk":"tidak","lampu_indikator":"tidak"}, {}, "Gangguan adaptor atau jalur daya", "Periksa sambungan adaptor dan coba stopkontak lain yang aman."),
("R2", {"daya_masuk":"ya","kipas_berputar":"ya","layar_tampil":"tidak"}, {}, "Gangguan tampilan atau RAM", "Pastikan kecerahan layar cukup dan lepaskan perangkat eksternal. Jika tetap gelap, hubungi teknisi."),
("R3", {"laptop_panas":"ya","kipas_kencang":"ya","mati_mendadak":"ya"}, {}, "Overheat atau ventilasi terhambat", "Letakkan laptop di permukaan keras dan datar serta pastikan ventilasi tidak tertutup."),
("R4", {"charger_terpasang":"ya","baterai_tidak_bertambah":"ya"}, {}, "Gangguan baterai atau sirkuit charging", "Periksa sambungan charger. Jika tetap sama, lakukan pemeriksaan teknisi."),
("R5", {"laptop_mati_saat_charger_dicabut":"ya"}, {}, "Dugaan degradasi baterai", "Periksa kesehatan baterai melalui fitur sistem operasi."),
("R6", {"booting_berhasil":"ya"}, {"keyboard_bermasalah":"ya","touchpad_bermasalah":"ya"}, "Gangguan driver atau perangkat input", "Periksa pengaturan input dan coba restart.")
]
QUESTIONS = {
"daya_masuk":"Apakah daya masuk ke laptop?","lampu_indikator":"Apakah lampu indikator menyala?",
"kipas_berputar":"Apakah kipas berputar?","layar_tampil":"Apakah tampilan muncul?",
"laptop_panas":"Apakah laptop terasa sangat panas?","kipas_kencang":"Apakah kipas bersuara kencang?",
"mati_mendadak":"Apakah laptop mati mendadak?","charger_terpasang":"Apakah charger terpasang?",
"baterai_tidak_bertambah":"Apakah persentase baterai tidak bertambah?","laptop_mati_saat_charger_dicabut":"Apakah laptop mati saat charger dicabut?",
"booting_berhasil":"Apakah laptop berhasil masuk sistem operasi?","keyboard_bermasalah":"Apakah keyboard bermasalah?",
"touchpad_bermasalah":"Apakah touchpad bermasalah?"}
def norm(v):
    if v is None or str(v).strip()=="" : return None
    x=str(v).strip().lower()
    if x in ("ya","yes","y","true","1"): return "ya"
    if x in ("tidak","no","n","false","0"): return "tidak"
    return None
def diagnose(facts):
    f={k:norm(v) for k,v in facts.items() if k in QUESTIONS}
    active=[]; incomplete=[]
    for rid, required, any_group, label, advice in RULES:
        if any(f.get(k)=="tidak" for k,v in required.items() if v=="ya") or any(f.get(k)=="ya" for k,v in required.items() if v=="tidak"):
            continue
        req_ok=all(f.get(k)==v for k,v in required.items())
        req_unknown=any(f.get(k) is None for k in required)
        if any_group:
            any_ok=any(f.get(k)==v for k,v in any_group.items())
            any_unknown=any(f.get(k) is None for k in any_group)
            if req_ok and any_ok: active.append((rid,label,advice))
            elif req_ok and any_unknown: incomplete.extend(k for k in any_group if f.get(k) is None)
        elif req_ok: active.append((rid,label,advice))
        elif req_unknown: incomplete.extend(k for k in required if f.get(k) is None)
    if active:
        return {"status":"diagnosis_found","diagnoses":[{"rule":a,"label":b,"advice":c} for a,b,c in active],
                "message":"Dugaan awal, bukan kepastian kerusakan."}
    if incomplete:
        keys=list(dict.fromkeys(incomplete))
        return {"status":"need_clarification","questions":[{"fact":k,"question":QUESTIONS[k]} for k in keys],
                "message":"Fakta belum cukup; jawab pertanyaan lanjutan."}
    return {"status":"not_mapped","diagnoses":[],"message":"Gejala belum dapat ditentukan oleh aturan yang tersedia. Pertimbangkan pemeriksaan teknisi."}
