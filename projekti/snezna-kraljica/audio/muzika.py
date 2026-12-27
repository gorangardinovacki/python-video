"""Muzika preko Gemini (Lyria 4), skrojena po scenama. python muzika.py IZLAZ.wav"""
import base64,json,pathlib,sys,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent; out=here/sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env=dict(l.split("=",1) for l in (here.parents[2]/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T="""Instrumental only, no vocals, no choir, no lyrics. Cinematic orchestral underscore for a spoken New Year winter fairy tale about a cruel Snow Queen who receives her first gift. 1 minute 11 seconds long. Celesta, glass bells, harp, felt piano, solo violin, string orchestra, light Slavic folk colour, soft sleigh bells. One simple memorable five-note lullaby motif. Starts in cold D minor, ends in warm D major. Classic old fairy-tale film score, elegant, leaves space for a narrator, never bombastic. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:11] Icy and majestic: glittering celesta and glass bells over dark low strings, a cold queen approaches.
[0:11 - 0:18] Urgent running strings and light timpani, people and animals flee through snow.
[0:18 - 0:27] Sudden calm: solo harp and one shy violin play the lullaby motif, a small brave boy.
[0:27 - 0:32] Cold angry string accents, tension rising.
[0:32 - 0:36] Everything thins to one held high violin note, wonder.
[0:36 - 0:39] Near silence, only the last note fading.
[0:39 - 0:43] Fragile solo felt piano, very sparse.
[0:43 - 0:49] The lullaby returns in warm major, violin and strings bloom, the emotional peak.
[0:49 - 1:02] Tender music-box lullaby, celesta and harp over soft warm strings, a cradle rocking.
[1:02 - 1:07] Quiet, hopeful, soft sleigh bells far away.
[1:07 - 1:11] Gentle glowing final D major chord with harp and bells, rings and fades."""
b={"model":"lyria-4","input":T,"response_format":{"type":"audio","mime_type":"audio/wav"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r=json.load(urllib.request.urlopen(q,timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[])]
a=[c for c in C if c.get("type")=="audio"]; print("\n".join(c.get("text","")[:1500] for c in C if c.get("type")=="text"))
if not a: sys.exit("nema audija "+json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"),out.stat().st_size)
