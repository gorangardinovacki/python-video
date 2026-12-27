"""Muzika preko Gemini (Lyria 4), skrojena po scenama. python muzika.py IZLAZ.wav"""
import base64,json,pathlib,sys,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent; out=here/sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env=dict(l.split("=",1) for l in (here.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T="""Instrumental only, no vocals, no choir, no lyrics. A deeply emotional, rich cinematic underscore for a spoken true story about a medieval mother who could never visit her child's grave. 2 minutes 7 seconds long. Solo cello and Byzantine-coloured solo violin, soft harp, felt piano, low string orchestra, very soft bells. Slow, about 58 BPM, D minor, ending in D major. One simple memorable five-note lullaby motif returns throughout. Dignified, intimate, luxurious string sound, never bombastic, leaves space for a narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:11] Lonely cello plays the lullaby motif over a low drone; longing.
[0:11 - 0:27] Tender and warm: harp and violin, a mother and her newborn, the lullaby in full.
[0:27 - 0:37] The warmth breaks: the melody stops halfway, only a low cello and one soft bell.
[0:37 - 0:48] Cold, wide, low strings, tension of a closed gate.
[0:48 - 1:02] Violin and strings slowly grow with restrained grief, the lullaby in minor.
[1:02 - 1:06] The strings rise to the emotional peak and stop.
[1:06 - 1:10] Near silence: one very quiet high string note fading out.
[1:10 - 1:21] Dark low strings, soft distant timpani, loss.
[1:21 - 1:32] Delicate harp and violin like golden thread, noble and rich.
[1:32 - 1:42] Passionate cello, a storm in the soul, the fullest string sound of the piece.
[1:42 - 1:49] It falls to fragile solo piano.
[1:49 - 2:01] The lullaby returns warm, violin and cello together, slowly opening to D major.
[2:01 - 2:07] Gentle, comforting last chord with harp, rings and fades."""
b={"model":"lyria-4","input":T,"response_format":{"type":"audio","mime_type":"audio/wav"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r=json.load(urllib.request.urlopen(q,timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[])]
a=[c for c in C if c.get("type")=="audio"]; print("\n".join(c.get("text","")[:1500] for c in C if c.get("type")=="text"))
if not a: sys.exit("nema audija "+json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"),out.stat().st_size)
