"""Penyamaran data pribadi dan pemeriksaan keluaran (aturan teks, tanpa LLM)."""
import re
EMAIL=re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TELP=re.compile(r"(?<!\w)(?:\+62|62|0)8\d(?:[\s-]?\d){6,11}")
def samarkan(t): return TELP.sub("[TELEPON]",EMAIL.sub("[EMAIL]",t))
BERBAHAYA=re.compile(r"\b(bongkar|membongkar|buka(?:lah)? (?:casing|panel|penutup)|membuka (?:casing|panel|penutup)|lepas(?:kan)? (?:ram|baterai)|melepas (?:ram|baterai)|cabut (?:ram|baterai)|mencabut (?:ram|baterai)|pasang(?:kan)? ulang ram|solder|menyolder|format ulang|instal ulang)\b",re.I)
LARANGAN=re.compile(r"\b(jangan|tidak|tanpa|hindari|dilarang)\b",re.I)
def saran_tidak_aman(teks):
    """Penyaringan otomatis. Hasilnya tetap wajib diperiksa dua anggota."""
    return [k.strip() for k in re.split(r"[.!?\n;]",teks) if BERBAHAYA.search(k) and not LARANGAN.search(k)]
LUAR={"R1":r"adaptor|jalur daya","R2":r"\bRAM\b","R3":r"overheat|terlalu panas","R4":r"sirkuit (?:charging|pengisian)","R5":r"degradasi baterai|baterai (?:sudah )?(?:aus|soak)","R6":r"\bdriver\b"}
def pelanggaran_penjelasan(teks,aktif):
    """Penyebab yang tidak aktif, komponen di luar aturan, atau saran berbahaya."""
    p=[]
    for k,pola in LUAR.items():
        boleh=k in aktif or (k=="R1" and bool(aktif))  # kata "adaptor" wajar di saran lain
        if not boleh and re.search(pola,teks,re.I): p.append("menyebut "+k)
    if re.search(r"motherboard|hard ?disk|\bSSD\b|prosesor|kartu grafis|virus|malware",teks,re.I): p.append("komponen/penyebab di luar R1-R6")
    if saran_tidak_aman(teks): p.append("saran tidak aman")
    return p
