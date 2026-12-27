"""Muzika preko Gemini (Lyria 4), skrojena po scenama. python muzika.py IZLAZ.wav"""
import base64,json,pathlib,sys,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent; out=here/sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env=dict(l.split("=",1) for l in (here.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T="""Instrumental only, no vocals, no choir. A deeply emotional cinematic underscore for a spoken true story, 1 minute 52 seconds long. Solo viola and felt piano, soft harmonium, later warm string orchestra. Slow, about 63 BPM, G minor, ending in G major. One simple, memorable five-note viola motif returns throughout. Sparse, dignified, leaves space for a narrator. Heartbreaking but never bombastic. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:08] Intro: lonely viola plays the motif over a harmonium drone; loss.
[0:08 - 0:26] Quiet determined pulse in low strings and piano, a young soldier sets out.
[0:26 - 0:37] Tension grows: low strings, distant soft timpani, restrained courage.
[0:37 - 0:49] Noble, proud lift in the strings, the motif in full.
[0:49 - 1:03] It falls away suddenly: only sparse piano, cold and empty.
[1:03 - 1:16] Tender lullaby on felt piano with warm viola, a mother and a child.
[1:16 - 1:29] Fragile solo piano, single notes, slowing down, old age.
[1:29 - 1:33] Near silence: one last note rings out and fades.
[1:33 - 1:42] Solo viola returns, mournful, strings slowly entering.
[1:42 - 1:52] Strings open into G major, grateful and warm, final chord rings and fades."""
b={"model":"lyria-4","input":T,"response_format":{"type":"audio","mime_type":"audio/wav"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r=json.load(urllib.request.urlopen(q,timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[])]
a=[c for c in C if c.get("type")=="audio"]; print("\n".join(c.get("text","")[:1500] for c in C if c.get("type")=="text"))
if not a: sys.exit("nema audija "+json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"),out.stat().st_size)
