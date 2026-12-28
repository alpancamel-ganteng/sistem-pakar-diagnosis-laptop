"""Alur versi 2: samarkan -> LLM 1 -> konfirmasi -> Forward Chaining -> LLM 2 -> validasi."""
import json
from . import llm
from .engine import FAKTA, diagnosis
from .knowledge import SARAN, PENUTUP
from .prompts import EKSTRAKSI, PENJELASAN
from .safety import samarkan, pelanggaran_penjelasan

def ekstrak(keluhan):
    r=llm.panggil(EKSTRAKSI,samarkan(keluhan),json_mode=True)
    d=llm.baca_json(r["teks"]); mentah=d.get("fakta") if d else None
    r["valid"]=isinstance(mentah,dict)
    r["fakta"]={k:v for k,v in (mentah or {}).items() if k in FAKTA and v in ("ya","tidak")} if r["valid"] else {}
    return r

def templat(aktif):
    bagian=[f"Dugaan: {SARAN[k][0]}. {SARAN[k][1]} {SARAN[k][2]}" for k in (aktif or ["BELUM"])]
    return " ".join(bagian)+" "+PENUTUP

def jelaskan(hasil,fakta):
    aktif=hasil.aturan_dilaporkan
    data={"dugaan":[{"nama":SARAN[k][0],"saran":SARAN[k][1],"ke_teknisi":SARAN[k][2]} for k in (aktif or ["BELUM"])],"fakta":fakta}
    r=llm.panggil(PENJELASAN,json.dumps(data,ensure_ascii=False))
    r["pelanggaran"]=pelanggaran_penjelasan(r["teks"],aktif) if r["teks"].strip() else ["keluaran kosong"]
    r["final"]=templat(aktif) if r["pelanggaran"] else r["teks"].strip()
    return r
