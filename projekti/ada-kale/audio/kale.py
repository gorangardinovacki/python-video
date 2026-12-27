"""Pasus sa 'Ada Kale' / 'Adu Kale' na vise nacina zapisa (kale/*.wav), za ugradnju u v6. python kale.py"""
import base64,json,pathlib,urllib.request as u,urllib.error,re
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent
env=dict(l.strip().split("=",1) for l in (H.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and l[0]!="#")
P="Zvalo se Ada Kale. Tursko ostrvo, nadomak srpske obale, kod Tekije.\n\nHiljadu osamsto sedamdeset osme, velike sile su u Berlinu crtale novu kartu Balkana. A Adu Kale su, kažu, prosto zaboravile."
def cir(t):
    for a,b in [("lj","љ"),("nj","њ"),("dž","џ")]: t=t.replace(a,b)
    return t.translate(str.maketrans("abvgdđežzijklmnoprstćufhcčšABVGDĐEŽZIJKLMNOPRSTĆUFHCČŠ","абвгдђежзијклмнопрстћуфхцчшАБВГДЂЕЖЗИЈКЛМНОПРСТЋУФХЦЧШ"))
N={"uzor":"Njih dve su bile male. Male su bile, kažu.","a":P,"b":P.replace("Kale","Kȃle"),"c":P.replace("Kale","Kâle"),"d":cir(P),"e":cir(P).replace("Кале","Ка̑ле"),"f":P.replace("Kale. Tursko","Kȃle, tursko").replace("Kale","Kȃle")}
S=("warm, sincere female storyteller, natural intonation, unhurried pace; native Serbian speaker from Belgrade, standard Serbian ekavian pronunciation and accent, no foreign accent; "
 "very clear careful articulation, every word fully pronounced; full, present, evenly projected voice; never whispering, never breathy; "
 "the word Kale rhymes perfectly with the Serbian word 'male' in 'Njih dve su bile male': LONG falling stressed A, then a VERY SHORT, light, unstressed e that stops at once; never lengthen the final e, not even before a pause")
def g(k):
    f=H/"kale"/(k+".wav")
    if f.exists(): return k,"postoji"
    b={"model":"gemini-3.8-flash-tts","input":[{"type":"user_input","content":[{"type":"text","text":N[k],"annotations":[{"type":"speech_metadata","style":S}]}]}],"response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":"Sulafat"}]}}
    try:
        r=json.load(u.urlopen(u.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":env["GEMINI_API_KEY"].strip("\"'")}),timeout=50))
        f.write_bytes(base64.b64decode([c for s in r["steps"] for c in s.get("content",[]) if c.get("type")=="audio"][0]["data"]));return k,"ok"
    except urllib.error.HTTPError as e: return k,e.read().decode()[:150]
    except Exception as e: return k,repr(e)[:100]
with ThreadPoolExecutor(4) as e: print(*e.map(g,N))
