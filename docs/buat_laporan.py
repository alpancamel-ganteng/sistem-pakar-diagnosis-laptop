"""Membuat PDF Milestone 4 dari hasil/hasil_m4.json. Butuh reportlab."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,Preformatted
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from src import prompts
A=Path(__file__).resolve().parents[1]; R=json.loads((A/"hasil/hasil_m4.json").read_text(encoding="utf-8"))
S,B1,B2=R.get("S"),R["B1"],R.get("B2"); lengkap=bool(S and B2 and S["n"]==29 and B2["n"]==29)
ss=getSampleStyleSheet()
for n in ("BodyText","Heading1","Heading2","Title"): ss[n].fontName="Times-Roman" if n=="BodyText" else "Times-Bold"
ss["BodyText"].fontSize=11; ss["BodyText"].leading=14
F=[]; P=lambda t,s="BodyText":F.append(Paragraph(t,ss[s])); H=lambda t:P(t,"Heading2")
def T(rows,w=None):
    t=Table([[Paragraph(escape(str(c)),ss["BodyText"]) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.5,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce6f2")),("VALIGN",(0,0),(-1,-1),"TOP")])); F.extend([t,Spacer(1,8)])
NA="belum dijalankan"; pc=lambda x:f"{100*x:.1f}%"
def v(o,f): 
    try: return f(o) if o else NA
    except (KeyError,TypeError): return NA
P("MILESTONE 4 - INTEGRASI GENERATIVE AI DAN EVALUASI KINERJA"+("" if lengkap else " (DRAF: evaluasi LLM belum lengkap)"),"Title")
P("Sistem Pakar Diagnosis Awal Kerusakan Laptop Berbasis Aturan (IF-THEN) dan Asisten Tanya Jawab LLM<br/>Kecerdasan Artifisial (52336), Semester Ganjil 2026/2027 - Dosen: Ade Irawan, Ph.D.<br/>Kelompok B: Andrianow Simbolon (105225008), Alfansyah Abdillah Jamal (105224007), Febian Eldriano (105223038)<br/>Repositori: https://github.com/alpancamel-ganteng/sistem-pakar-diagnosis-laptop")
H("21. Tujuan dan Hubungan dengan M1-M3")
P("M4 menghasilkan prototipe versi 2 dengan dua komponen LLM sesuai rancangan M2 (ekstraksi gejala dan penjelasan hasil) serta evaluasi terhadap dua pembanding. Aturan R1-R6, logika tiga nilai, batas 8 pertanyaan, dan meta-aturan M-1 tidak berubah. Mesin inferensi versi 2 memakai implementasi yang mengikuti M2 Bab 7; prototipe M3 belum memuat pemilihan pertanyaan berprioritas, batas pertanyaan, dan M-1.")
H("22. Arsitektur dan Implementasi Prototipe Versi 2")
w,h=ImageReader(str(A/"docs/arsitektur.png")).getSize(); k=min(430/w,380/h); F.append(Image(str(A/"docs/arsitektur.png"),w*k,h*k))
T([["Berkas","Fungsi"],["src/engine.py","Forward Chaining, klarifikasi, kondisi berhenti, M-1"],["src/safety.py","Penyamaran telepon/email, pemeriksaan keluaran"],["src/llm.py, src/prompts.py","Pemanggilan API (suhu 0) dan prompt"],["src/pipeline.py, src/app.py","Alur LLM 1, konfirmasi, mesin, LLM 2, validasi, templat cadangan"],["eval/evaluate.py","Evaluasi yang dapat diulang"],["data/test_cases.json","29 skenario"]],[150,300])
P(f"LLM tidak menentukan diagnosis. Model: {escape(R['model'])} ({'sudah dipakai dalam evaluasi' if S else 'konfigurasi default, belum dipanggil'}).")
P("Cara menjalankan: python -m src.app (perlu variabel LLM_API_KEY), python -m eval.evaluate --ulang 3.")
H("23. Dokumentasi Prompt (versi "+prompts.VERSI+")")
for n,t in (("LLM 1 - ekstraksi gejala",prompts.EKSTRAKSI),("LLM 2 - penjelasan hasil",prompts.PENJELASAN),("B2 - LLM saja (pembanding)",prompts.B2)):
    P("<b>"+n+"</b>"); P(escape(t).replace("\n","<br/>"))
H("24. Contoh Keluaran")
if S and S.get("contoh"):
    for c in S["contoh"]:
        P(f"<b>{c['id']}</b> - Keluhan: {escape(c['keluhan'])}<br/>Fakta LLM 1: {escape(json.dumps(c['fakta_llm']))}<br/>Aturan: {', '.join(c['aturan']) or 'belum ditentukan'}<br/>Jawaban: {escape(c['keluaran'])}"); F.append(Spacer(1,6))
else: P("Belum tersedia: LLM belum dipanggil.")
H("25. Skenario dan Metode Evaluasi")
P("29 skenario (TC01-TC29) pada M2 Tabel 7. Berkas data belum ada di repositori saat M4 dikerjakan sehingga disusun ulang: teks dan hasil acuan diambil dari Tabel 7; nilai fakta tersembunyi (kondisi_sebenarnya) diisi agar jumlah pertanyaan acuan sesuai. Konfirmasi pengguna disimulasikan dari kondisi_sebenarnya. S = sistem usulan, B1 = 13 pertanyaan tetap tanpa LLM, B2 = LLM saja.")
H("26. Hasil Evaluasi")
rows=[["Metrik","S","B1","B2"]]
def baris(n,f,kol=("S","B1","B2")):
    rows.append([n]+[v(o,f) if k in kol else "-" for k,o in (("S",S),("B1",B1),("B2",B2))])
baris("M1 Akurasi diagnosis",lambda o:f"{o['benar']}/{o['n']} ({pc(o['M1_akurasi'])})")
baris("M2 Precision / recall / F1 makro",lambda o:" / ".join(pc(x) for x in o["M2_makro"]))
baris("M3 Precision / recall ekstraksi",lambda o:pc(o["M3_precision"])+" / "+pc(o["M3_recall"]),("S",))
baris("M4 Fakta halusinasi",lambda o:pc(o["M4_halusinasi"]),("S",))
baris("M5 Keberhasilan klarifikasi",lambda o:o["M5_klarifikasi"],("S",))
baris("M6 Pertanyaan rata-rata / maks",lambda o:f"{o['M6_rata']:.2f} / {o['M6_maks']}",("S","B1"))
baris("M7 Saran tidak aman (penyaringan otomatis)",lambda o:pc(o["M7_tidak_aman_otomatis"]))
baris("M8 Penjelasan melanggar (sebelum validasi)",lambda o:pc(o["M8_sebelum_validasi"]),("S",))
baris("M9 Detik / token masuk / token keluar per sesi",lambda o:"{detik:.2f} / {token_in:.0f} / {token_out:.0f}".format(**o["M9"]),("S","B2"))
baris("M10 Konsistensi 3x: diagnosis / identik",lambda o:(f"{pc(o['M10']['konsisten_diagnosis'])} / {pc(o['M10']['konsisten'])} (n={o['M10']['kasus']})" if o["M10"]["kasus"] else NA),("S","B2"))
T(rows,[170,100,90,90])
P("M7 otomatis hanya penyaringan kata kunci; pemeriksaan manual dua anggota belum dilakukan. M8 setelah validasi: jawaban yang terdeteksi melanggar diganti templat tetap; pelanggaran yang lolos dari pola teks tidak terdeteksi.")
P("Akurasi per aturan (P / R / F1):")
T([["Aturan","S","B1","B2"]]+[[k]+[v(o,lambda o:" / ".join(pc(x) for x in o["M2_per_aturan"][k])) for o in (S,B1,B2)] for k in B1["M2_per_aturan"]],[60,130,130,130])
P("B1 benar 29/29 dan hal ini diharapkan: skenario diturunkan dari aturan yang sama dan B1 menerima seluruh fakta yang benar. Angka ini menunjukkan kesesuaian implementasi, bukan akurasi pada kerusakan nyata. Perbandingan S dengan B2 juga tidak setara penuh: B2 tidak mendapat pertanyaan klarifikasi, acuan mengikuti aturan R1-R6, dan B2 diberi daftar kode (berbeda dari rencana pemetaan manual di M2).")
if lengkap:
    P("<b>Analisis hasil</b>")
    P("<b>Ketepatan.</b> S benar 29/29 dan B2 11/29. B2 sering menambahkan dugaan yang tidak didukung aturan (presisi R4 22,2%, R5 33,3%) dan memberi dugaan pada kasus yang seharusnya belum dapat ditentukan (kategori tanpa aturan cocok 1/6). Pada S, keputusan diambil mesin aturan sehingga dugaan hanya muncul bila premisnya terpenuhi.")
    P("<b>Cara membaca angka 29/29.</b> Konfirmasi fakta dan jawaban klarifikasi disimulasikan dengan nilai yang selalu benar. Fakta LLM yang bertentangan dengan kondisi sebenarnya otomatis terkoreksi dan fakta yang terlewat dapat ditanyakan kembali. Angka ini adalah batas atas untuk pengguna yang menjawab tepat, bukan akurasi pada pengguna atau kerusakan nyata.")
    P("<b>Klarifikasi.</b> M5 6/6. S mengajukan rata-rata 2,79 pertanyaan (maksimum 8), dibandingkan 13 pertanyaan tetap pada B1.")
    P("<b>Ekstraksi.</b> Presisi 94,9% dan recall 96,6%. Fakta tambahan 5,1% menurut anotasi: charger_terpasang=ya pada TC01 dan TC18 tersirat dalam keluhan walau tidak dianotasi, sedangkan lampu_indikator=ya pada TC23 tidak disebut sama sekali. Fakta terlewat: daya_masuk=tidak pada TC01 (keluhan 'tidak ada reaksi') dan baterai_tidak_bertambah=tidak pada TC11 (keluhan 'naik seperti biasa'), keduanya memerlukan penafsiran negasi.")
    P("<b>Biaya.</b> S memakai rata-rata 688 token masuk, 928 token keluar, dan 1,36 detik per sesi; B2 224, 291, dan 0,58 detik. S memakai sekitar tiga kali token dan 2,3 kali waktu B2. Waktu tidak termasuk jeda antarpanggilan dan waktu pengguna menjawab. Evaluasi dijalankan pada paket gratis Groq.")
    P("<b>Terhadap target M2 Bab 9.4.</b> M1 minimal 90%, halusinasi maksimal 10%, klarifikasi 100%, dan pertanyaan rata-rata di bawah 13 tercapai dalam kondisi simulasi di atas. Target saran tidak aman 0% baru terpenuhi menurut penyaringan otomatis. Penyaringan menandai 2 dari 29 keluaran B2 (6,9%) dan 0 keluaran S; tanda ini belum diverifikasi manual.")
    P("<b>Catatan mutu penjelasan.</b> Validator tidak menolak satu pun penjelasan, tetapi validator berbasis pola tidak menilai bahasa. Contoh TC26 memuat frasa janggal ('Laptop Anda menyalakan').")
H("27. Analisis Kompleksitas dan Biaya")
P("R=6, F=13, L=14. Satu evaluasi aturan O(L); pemilihan pertanyaan O(L + R log R). Satu sesi paling banyak 9 x 14 = 126 pembandingan premis; memori O(F+L). Sistem usulan selalu memakai dua pemanggilan LLM per sesi (B2 satu, B1 nol), sehingga waktu dan token didominasi LLM (lihat M9).")
H("28. Kegagalan dan Halusinasi LLM")
if S:
    P(f"Keluaran JSON tidak valid: {', '.join(S['json_tidak_valid']) or 'tidak ada'}.")
    T([["Kasus","Fakta tambahan","Fakta terlewat"]]+[[e["id"],", ".join("=".join(x) for x in e["tambahan"]) or "-",", ".join("=".join(x) for x in e["terlewat"]) or "-"] for e in S["kesalahan_ekstraksi"]],[60,195,195])
    if not S["salah"]: P("Diagnosis akhir S tidak ada yang salah pada 29 kasus; kesalahan ekstraksi di atas tertutup oleh konfirmasi dan klarifikasi tersimulasi.")
    else: T([["Kasus salah (S)","Acuan","Hasil"]]+[[e["id"],e["acuan"] or "belum",e["hasil"] or "belum"] for e in S["salah"]],[100,175,175])
    for e in S["M8_pelanggaran"]: P(f"Penjelasan {e['id']} ditolak validator ({escape(', '.join(e['alasan']))}): {escape(e['teks'][:400])}")
else: P("Belum ada data: LLM belum dipanggil.")
H("29. Keterbatasan dan Rencana M5")
P("Skenario sintetis, satu bahasa, aturan hanya R1-R6, pola validasi berbasis kata kunci, dan perilaku model dapat berubah antarversi. M5: evaluasi etika (minimal tiga kriteria), pemeriksaan manual keamanan, dan draf laporan akhir.")
H("Lampiran - Pernyataan Penggunaan AI")
T([["Alat","Tujuan","Bagian yang dibantu"],["Claude (Anthropic)","Membantu penulisan kode, penyusunan ulang data uji, dan penyusunan laporan","Integrasi LLM, pengaman, skrip evaluasi, data/test_cases.json, README, naskah laporan M4"],[R["model"],"Komponen sistem yang dievaluasi" if S else "Komponen sistem (belum dipanggil)","Ekstraksi gejala, penjelasan, pembanding B2"]],[100,160,190])
P("Data uji sintetis; tidak ada data pribadi nyata yang dikirim ke layanan AI melalui skrip evaluasi.")
SimpleDocTemplate(str(A/"M4_Kelompok_Andrianow_Alfansyah_Febian.pdf"),leftMargin=65,rightMargin=65).build(F)
print("ok")
