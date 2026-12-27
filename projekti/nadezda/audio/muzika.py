"""Muzika preko Gemini (Lyria 4), skrojena po scenama. python muzika.py IZLAZ.wav"""
import base64,json,pathlib,sys,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent; out=here/sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env=dict(l.split("=",1) for l in (here.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T="""Instrumental only, no vocals, no choir, no drums. A deeply emotional cinematic underscore for a spoken true story, 1 minute 52 seconds long. Solo felt piano and solo cello, later warm string orchestra. Slow, about 66 BPM, D minor, ending in D major. One simple, memorable four-note piano motif returns throughout. Sparse, intimate, leaves space for a narrator. Tender and heartbreaking, never bombastic.
[0:00 - 0:10] Intro: lonely felt piano motif, close and quiet, over a low cello drone.
[0:10 - 0:31] Piano motif with gentle moving arpeggios and light pizzicato strings; hopeful, a young painter travelling.
[0:31 - 0:41] Turn darker: cello melody takes over, grief, piano only on low notes.
[0:41 - 0:54] Tension: slow pulsing low strings swelling, uneasy.
[0:54 - 1:07] Everything drops away: only very soft solo piano, single notes, fragile, like a last conversation.
[1:07 - 1:12] Near silence: one last piano note rings out and fades.
[1:12 - 1:20] Solo cello plays the motif alone, mournful.
[1:20 - 1:34] Warm strings enter and open into major, light returning.
[1:34 - 1:44] The full string orchestra carries the motif to its emotional peak, soaring and grateful.
[1:44 - 1:52] Outro: strings thin out, solo piano plays the motif one last time in major and the final chord rings and fades to silence."""
b={"model":"lyria-4","input":T,"response_format":{"type":"audio","mime_type":"audio/wav"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r=json.load(urllib.request.urlopen(q,timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[])]
a=[c for c in C if c.get("type")=="audio"]; print("\n".join(c.get("text","")[:1500] for c in C if c.get("type")=="text"))
if not a: sys.exit("nema audija "+json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"),out.stat().st_size)
