"""Muzika preko Gemini (Lyria 4), skrojena po scenama. python muzika.py IZLAZ.wav"""
import base64,json,pathlib,sys,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent; out=here/sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env=dict(l.split("=",1) for l in (here.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T="""Instrumental only, no vocals, no choir, no lyrics. A tender, deeply emotional cinematic underscore for a spoken story about an old village blacksmith in Serbia in 1917 who invents letters from their lost son to keep his wife alive. 2 minutes 4 seconds long. Felt piano, solo violin with a warm Balkan folk colour, soft accordion far away, cello, small string orchestra, gentle music box. Slow, about 60 BPM, starts in A minor, ends in A major. One simple lullaby motif of six notes returns throughout. Intimate, human, never bombastic, never horror, leaves space for a narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:04] A single felt piano plays the lullaby motif.
[0:04 - 0:21] Lonely winter: piano and low cello, cold and sparse.
[0:21 - 0:31] The bad news: melody stops, one low held cello note, very quiet.
[0:31 - 0:42] Held breath, then the first warm piano chord, a small hope.
[0:42 - 0:49] Gentle pulse, soft plucked strings, work and night.
[0:49 - 0:55] Bright and warm: violin, music box and accordion bloom like sunlight on the sea, the happiest moment.
[0:55 - 1:06] The lullaby in full, tender and playful, like a sweet secret.
[1:06 - 1:14] Strings lift with the return of soldiers, then suddenly empty, one piano note.
[1:14 - 1:24] Very quiet low strings, confession.
[1:24 - 1:41] Fragile solo violin, slowly growing, tears and a small smile.
[1:41 - 1:44] The lullaby reaches its most emotional note and stops.
[1:44 - 1:47] Almost silence, only a fading high string note.
[1:47 - 1:54] Solo piano, the lullaby again, very soft.
[1:54 - 2:04] Violin, accordion and strings join, warm A major, comforting last chord that rings and fades."""
b={"model":"lyria-4","input":T,"response_format":{"type":"audio","mime_type":"audio/wav"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r=json.load(urllib.request.urlopen(q,timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[])]
a=[c for c in C if c.get("type")=="audio"]; print("\n".join(c.get("text","")[:1500] for c in C if c.get("type")=="text"))
if not a: sys.exit("nema audija "+json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"),out.stat().st_size)
