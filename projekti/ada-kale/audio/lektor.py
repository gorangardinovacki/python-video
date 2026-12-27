"""Gemini slusa snimak i trazi greske u izgovoru. python lektor.py v1.wav [model]"""
import base64,json,pathlib,subprocess,sys,urllib.request,urllib.error
H=pathlib.Path(__file__).resolve().parent
env=dict(l.split("=",1) for l in (H.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
k=env["GEMINI_API_KEY"].strip().strip("\"'"); U="https://generativelanguage.googleapis.com/v1beta/"
if sys.argv[1]=="--modeli":
    r=json.load(urllib.request.urlopen(urllib.request.Request(U+"models?pageSize=200",headers={"x-goog-api-key":k}),timeout=40))
    print([m["name"][7:] for m in r["models"] if "generateContent" in m.get("supportedGenerationMethods",[]) and "gemini-3" in m["name"]]); sys.exit()
mp3=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-b:a","128k","-f","mp3","-"],capture_output=True).stdout
T=pathlib.Path(sys.argv[3] if len(sys.argv)>3 else H.parent/"naracija.txt").read_text(encoding="utf-8")
P="""Ti si strogi lektor za srpski jezik. Preslušaj snimak od početka do kraja i uporedi ga sa tekstom ispod, reč po reč.
Prijavi SAMO ono što stvarno čuješ: progutan ili zamenjen glas, pogrešan akcenat koji menja ili kvari reč, nerazgovetan kraj reči, izostavljenu ili dodatu reč, neprirodnu pauzu usred misli, strani (nesrpski) naglasak, šapat ili preterano tih, zadihan glas.
Za svaku stavku: vreme mm:ss, reč iz teksta, kako zvuči, ozbiljnost (mala / srednja / velika). Ako je nešto ispravno, ne pominji. Ne izmišljaj greške. Na kraju jednom rečenicom oceni snimak od 1 do 10 po razgovetnosti i toplini.

TEKST:
"""+T
b={"contents":[{"parts":[{"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(mp3).decode()}},{"text":P}]}],"generationConfig":{"temperature":0}}
m=sys.argv[2]
try: r=json.load(urllib.request.urlopen(urllib.request.Request(U+f"models/{m}:generateContent",json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":k}),timeout=170))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code} {e.read().decode()[:400]}")
print("=====",sys.argv[1],"\n"+"".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"]))
