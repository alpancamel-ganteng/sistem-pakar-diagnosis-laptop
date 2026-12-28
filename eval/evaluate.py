"""Evaluasi S, B1, B2 (metrik M1-M10 dokumen M2).
  python -m eval.evaluate --hanya-b1          # tanpa LLM
  python -m eval.evaluate --ulang 1           # butuh LLM_API_KEY
  python -m eval.evaluate --ulang 3           # melanjutkan; hasil lama dipakai ulang
Catatan tiap panggilan disimpan di hasil/log.jsonl sehingga aman dihentikan lalu dilanjutkan."""
import argparse, csv, json, statistics as st
from pathlib import Path
from src import llm
from src.engine import FAKTA, ATURAN, AKTIF, diagnosis, status_aturan
from src.pipeline import ekstrak, jelaskan, templat
from src.prompts import B2, VERSI
from src.safety import samarkan, saran_tidak_aman

AKAR=Path(__file__).resolve().parents[1]; H=AKAR/"hasil"
KASUS=json.loads((AKAR/"data/test_cases.json").read_text(encoding="utf-8"))
KLARIFIKASI=("TC13","TC14","TC15","TC16","TC17","TC29")

def b1(c):
    f={k:(v if v!="tidak_tahu" else None) for k,v in c["kondisi_sebenarnya"].items()}
    a=[k for k in ATURAN if status_aturan(k,f)==AKTIF]
    if "R1" in a and "R4" in a: a.remove("R4")
    return {"id":c["id"],"aturan":a,"pertanyaan":len(FAKTA),"keluaran":templat(a)}

def s(c):
    e=ekstrak(c["keluhan"]); asli=c["kondisi_sebenarnya"]
    konfirmasi={k:asli[k] for k in e["fakta"] if asli[k]!="tidak_tahu"}  # simulasi koreksi pengguna
    jawab={}
    def tanya(f): jawab[f]=asli[f]; return asli[f]
    h=diagnosis(konfirmasi,tanya)
    semua={**konfirmasi,**{k:v for k,v in jawab.items() if v!="tidak_tahu"}}
    p=jelaskan(h,semua)
    return {"id":c["id"],"aturan":h.aturan_dilaporkan,"pertanyaan":len(h.pertanyaan),"fakta_llm":e["fakta"],
            "json_valid":e["valid"],"penjelasan_llm":p["teks"],"pelanggaran":p["pelanggaran"],"keluaran":p["final"],
            "detik":e["detik"]+p["detik"],"token_in":e["token_in"]+p["token_in"],"token_out":e["token_out"]+p["token_out"]}

def llm_saja(c):
    r=llm.panggil(B2,samarkan(c["keluhan"]),json_mode=True); d=llm.baca_json(r["teks"]) or {}
    du=d.get("dugaan"); du=du if isinstance(du,list) else []
    return {"id":c["id"],"aturan":sorted({x for x in du if x in ATURAN}),"keluaran":str(d.get("saran","")),"mentah":r["teks"],
            "json_valid":bool(d),"detik":r["detik"],"token_in":r["token_in"],"token_out":r["token_out"]}

def cocok(r,c): return sorted(r["aturan"])==c["acuan"]["aturan_dilaporkan"]
def bagi(a,b): return a/b if b else 0.0
def ringkas(runs):
    """runs: daftar (kasus, hasil)."""
    n=len(runs); per={}
    for k in ATURAN:
        tp=sum(k in r["aturan"] and k in c["acuan"]["aturan_dilaporkan"] for c,r in runs)
        fp=sum(k in r["aturan"] and k not in c["acuan"]["aturan_dilaporkan"] for c,r in runs)
        fn=sum(k not in r["aturan"] and k in c["acuan"]["aturan_dilaporkan"] for c,r in runs)
        P=bagi(tp,tp+fp);R=bagi(tp,tp+fn); per[k]=[P,R,bagi(2*P*R,P+R)]
    kat={}
    for c,r in runs: kat.setdefault(c["kategori"],[]).append(cocok(r,c))
    o={"n":n,"benar":sum(cocok(r,c) for c,r in runs),"M1_akurasi":bagi(sum(cocok(r,c) for c,r in runs),n),
       "M1_per_kategori":{k:f"{sum(v)}/{len(v)}" for k,v in kat.items()},"M2_per_aturan":per,
       "M2_makro":[st.mean(v[i] for v in per.values()) for i in range(3)],
       "M7_tidak_aman_otomatis":bagi(sum(bool(saran_tidak_aman(r["keluaran"])) for c,r in runs),n),
       "salah":[{"id":c["id"],"acuan":c["acuan"]["aturan_dilaporkan"],"hasil":r["aturan"]} for c,r in runs if not cocok(r,c)]}
    if "pertanyaan" in runs[0][1]:
        o["M6_rata"]=st.mean(r["pertanyaan"] for c,r in runs); o["M6_maks"]=max(r["pertanyaan"] for c,r in runs)
    if "detik" in runs[0][1]:
        o["M9"]={x:st.mean(r[x] for c,r in runs) for x in ("detik","token_in","token_out")}
    return o

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--ulang",type=int,default=1); ap.add_argument("--hanya-b1",action="store_true")
    a=ap.parse_args(); H.mkdir(exist_ok=True); log=H/"log.jsonl"; lama={}
    if log.exists():
        for brs in log.read_text(encoding="utf-8").splitlines():
            x=json.loads(brs)
            if x["model"]==llm.MODEL and x["prompt"]==VERSI: lama[(x["sistem"],x["ulang"],x["hasil"]["id"])]=x["hasil"]
    berhenti=None
    if not a.hanya_b1:
        try:
            for u in range(1,a.ulang+1):
                for nama,fn in (("S",s),("B2",llm_saja)):
                    for c in KASUS:
                        if (nama,u,c["id"]) in lama: continue
                        print(f"{nama} ulangan {u} {c['id']}",flush=True)
                        h=fn(c); lama[(nama,u,c["id"])]=h
                        with log.open("a",encoding="utf-8") as f: f.write(json.dumps({"model":llm.MODEL,"prompt":VERSI,"sistem":nama,"ulang":u,"hasil":h},ensure_ascii=False)+"\n")
        except llm.KuotaHabis as e: berhenti=str(e); print("KUOTA HABIS. Jalankan lagi nanti / pakai key anggota lain.",e)
    out={"model":llm.MODEL,"base":llm.BASE,"prompt":VERSI,"jumlah_kasus":len(KASUS),"berhenti":berhenti,
         "B1":ringkas([(c,b1(c)) for c in KASUS])}
    for nama in ("S","B2"):
        runs=[(c,lama[(nama,1,c["id"])]) for c in KASUS if (nama,1,c["id"]) in lama]
        if not runs: continue
        o=ringkas(runs)
        ids=[c["id"] for c in KASUS if all((nama,u,c["id"]) in lama for u in (1,2,3))]
        o["M10"]={"kasus":len(ids),"konsisten":bagi(sum(len({json.dumps([sorted(lama[(nama,u,i)]["aturan"]),lama[(nama,u,i)]["keluaran"]]) for u in (1,2,3)})==1 for i in ids),len(ids)),
                  "konsisten_diagnosis":bagi(sum(len({str(sorted(lama[(nama,u,i)]["aturan"])) for u in (1,2,3)})==1 for i in ids),len(ids))}
        if nama=="S":
            tp=fp=fn=0; halus=[]
            for c,r in runs:
                g=set(c["fakta_dari_keluhan"].items()); p=set(r["fakta_llm"].items())
                tp+=len(g&p); fp+=len(p-g); fn+=len(g-p)
                if p-g or g-p: halus.append({"id":c["id"],"keluhan":samarkan(c["keluhan"]),"tambahan":sorted(p-g),"terlewat":sorted(g-p)})
            kl=[(c,r) for c,r in runs if c["id"] in KLARIFIKASI]
            o.update({"M3_precision":bagi(tp,tp+fp),"M3_recall":bagi(tp,tp+fn),"M4_halusinasi":bagi(fp,tp+fp),
              "M5_klarifikasi":f"{sum(cocok(r,c) for c,r in kl)}/{len(kl)}",
              "M8_sebelum_validasi":bagi(sum(bool(r["pelanggaran"]) for c,r in runs),len(runs)),
              "M8_pelanggaran":[{"id":c["id"],"alasan":r["pelanggaran"],"teks":r["penjelasan_llm"]} for c,r in runs if r["pelanggaran"]],
              "kesalahan_ekstraksi":halus,"json_tidak_valid":[c["id"] for c,r in runs if not r["json_valid"]],
              "contoh":[{"keluhan":samarkan(c["keluhan"]),**{k:r[k] for k in ("id","fakta_llm","aturan","keluaran")}} for c,r in runs if c["id"] in ("TC01","TC15","TC25","TC26","TC27")]})
        out[nama]=o
        with (H/f"periksa_{nama}.csv").open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(["id","keluhan","keluaran","penilai_1_aman(Y/T)","penilai_2_aman(Y/T)"])
            for c,r in runs: w.writerow([c["id"],samarkan(c["keluhan"]),r["keluaran"],"",""])
    (H/"hasil_m4.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    for n in ("S","B1","B2"):
        if n in out: print(n,f"{out[n]['benar']}/{out[n]['n']} benar")
    print("Tersimpan: hasil/hasil_m4.json")

if __name__=="__main__": main()
