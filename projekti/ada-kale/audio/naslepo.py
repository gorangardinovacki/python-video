"""Gemini zapisuje sta cuje, bez uvida u tekst, u delovima od ~20 s sečenim na pauzama; poredi se sa naracijom.
python naslepo.py snimak.wav [tekst.txt]"""
import base64,concurrent.futures as cf,difflib,json,pathlib,re,subprocess,sys,time,urllib.request
H=pathlib.Path(__file__).resolve().parent; f=sys.argv[1]
env=dict(l.split("=",1) for l in (H.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
k=env["GEMINI_API_KEY"].strip().strip("\"'")
o=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","silencedetect=n=-38dB:d=0.45","-f","null","-"],capture_output=True,text=True,errors="replace").stderr
P=[(float(a)+float(b))/2 for a,b in zip(re.findall(r"silence_start: ([\d.]+)",o),re.findall(r"silence_end: ([\d.]+)",o))]
D=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
R=[0.0]
for p in P:
    if p-R[-1]>=16 and D-p>6: R.append(p)
R.append(D)
Q="Zapiši tačno ono što čuješ na snimku, na srpskom latinicom, glas po glas. Ne ispravljaj: ako je glas progutan, zamenjen ili dodat, zapiši reč onako kako zvuči, čak i ako takva reč ne postoji. Brojeve piši rečima. Vrati samo zapis."
def g(i):
    mp3=subprocess.run(["ffmpeg","-v","error","-ss",str(R[i]),"-to",str(R[i+1]),"-i",f,"-b:a","160k","-f","mp3","-"],capture_output=True).stdout
    b={"contents":[{"parts":[{"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(mp3).decode()}},{"text":Q}]}],"generationConfig":{"temperature":0}}
    for n in range(3):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":k}),timeout=60))
            return "".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"])
        except Exception as e: err=type(e).__name__; time.sleep(3)
    return "[GRESKA "+err+"]"
with cf.ThreadPoolExecutor(4) as p: Z=list(p.map(g,range(len(R)-1)))
n=lambda t:[w for w in (re.sub(r"[^a-zđžćčš]","",x.lower()) for x in t.split()) if w]
T=n(pathlib.Path(sys.argv[2] if len(sys.argv)>2 else H.parent/"naracija.txt").read_text(encoding="utf-8")); X=[(w,i) for i,z in enumerate(Z) for w in n(z)]; W=[w for w,_ in X]
print("==",f,"delova",len(Z),"reci",len(W),"/",len(T)); d=0
for op,i,j,a,b in difflib.SequenceMatcher(None,T,W,autojunk=False).get_opcodes():
    if op!="equal": d+=1; q=X[min(a,len(X)-1)][1]; print(f"  deo {R[q]:.0f}-{R[q+1]:.0f}s  tekst: {' '.join(T[i:j])!r}  cuje: {' '.join(W[a:b])!r}")
if not d: print("  sve reci iste kao u tekstu")
