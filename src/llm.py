"""Klien LLM (API bergaya OpenAI: Groq, Gemini, dll.) tanpa library tambahan."""
import json, os, re, time, urllib.request, urllib.error
BASE=os.environ.get("LLM_BASE_URL","https://api.groq.com/openai/v1")
MODEL=os.environ.get("LLM_MODEL","openai/gpt-oss-20b")
JEDA=float(os.environ.get("LLM_JEDA","8"))  # detik antar panggilan (batas token per menit)
class KuotaHabis(RuntimeError): pass
def panggil(sistem,isi,json_mode=False):
    body={"model":MODEL,"temperature":0,"messages":[{"role":"system","content":sistem},{"role":"user","content":isi}]}
    if json_mode: body["response_format"]={"type":"json_object"}
    req=urllib.request.Request(BASE.rstrip("/")+"/chat/completions",json.dumps(body).encode(),
        {"Authorization":"Bearer "+os.environ["LLM_API_KEY"],"Content-Type":"application/json","User-Agent":"diagnosis-laptop/2.0"})
    for coba in range(6):
        time.sleep(JEDA); t=time.time()
        try:
            with urllib.request.urlopen(req,timeout=60) as r: d=json.load(r)
            u=d.get("usage",{})
            return {"teks":d["choices"][0]["message"].get("content") or "","detik":time.time()-t,
                    "token_in":u.get("prompt_tokens",0),"token_out":u.get("completion_tokens",0)}
        except urllib.error.HTTPError as e:
            pesan=e.read().decode(errors="replace")[:400]
            if e.code==429:
                tunggu=float(e.headers.get("retry-after") or 20*(coba+1))
                if tunggu>300: raise KuotaHabis(pesan)
                print(f"  batas kuota, menunggu {tunggu:.0f} dtk"); time.sleep(tunggu)
            elif e.code>=500: time.sleep(10)
            elif e.code==400 and "json" in pesan.lower(): return {"teks":"","detik":time.time()-t,"token_in":0,"token_out":0,"galat":pesan}
            else: raise RuntimeError(f"HTTP {e.code}: {pesan}")
        except (urllib.error.URLError,TimeoutError) as e: print("  jaringan:",e); time.sleep(10)
    raise KuotaHabis("gagal setelah 6 percobaan")
def baca_json(teks):
    m=re.search(r"\{.*\}",teks,re.S)
    try: d=json.loads(m.group(0)) if m else None
    except json.JSONDecodeError: d=None
    return d if isinstance(d,dict) else None
