"""Muzika preko Gemini (Lyria 4) za paradoks-lazljivca, dve verzije.
Upotreba: python muzika.py m1.wav    ili    python muzika.py m2.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) < 2: sys.exit("upotreba: python muzika.py m1.wav | m2.wav")
out = here / sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env = dict(l.split("=", 1) for l in (here.parents[2] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))

VERZIJE = {
"m1.wav": """Instrumental only, no vocals, no choir. Underscore for a clever short film about the liar paradox, 1 minute 49 seconds long. Pizzicato strings, bass clarinet, celesta, soft ticking clock percussion, solo cello for the sad part. About 96 BPM, A minor. One simple memorable motif. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:07] Immediate hook: one short surprising accent, then a sneaky, playful curious motif.
[0:07 - 0:24] A light ticking pulse, like thinking about a riddle; small question-and-answer phrases.
[0:24 - 0:31] The motif runs in a circle, faster and dizzy, going up, then stops suddenly.
[0:31 - 0:36] Calm, wide, ancient and mysterious.
[0:36 - 0:52] A warm lyrical story begins, gentle and dignified.
[0:52 - 1:03] Night and insomnia: sparse, lonely, slowly darker, the pulse gets slower.
[1:03 - 1:13] Emotional peak: very quiet, one sad fragile melody alone.
[1:13 - 1:17] Almost silence, one held note.
[1:17 - 1:29] The ticking returns, intelligent and grand, growing in wonder.
[1:29 - 1:40] Playful and childlike, light and funny, the first motif in a brighter form.
[1:40 - 1:49] The curious motif for the last time, ends on an unresolved open question chord that rings out.""",
"m2.wav": """Instrumental only, no vocals, no choir. Underscore for a clever short film about the liar paradox, 1 minute 49 seconds long. Muted felt piano, warm analog synth pulse, marimba, soft upright bass, light brushed percussion, solo viola for the sad part. Modern documentary style. About 92 BPM, C minor. One simple memorable motif. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:07] Immediate hook: one short surprising accent, then a sneaky, playful curious motif.
[0:07 - 0:24] A light ticking pulse, like thinking about a riddle; small question-and-answer phrases.
[0:24 - 0:31] The motif runs in a circle, faster and dizzy, going up, then stops suddenly.
[0:31 - 0:36] Calm, wide, ancient and mysterious.
[0:36 - 0:52] A warm lyrical story begins, gentle and dignified.
[0:52 - 1:03] Night and insomnia: sparse, lonely, slowly darker, the pulse gets slower.
[1:03 - 1:13] Emotional peak: very quiet, one sad fragile melody alone.
[1:13 - 1:17] Almost silence, one held note.
[1:17 - 1:29] The ticking returns, intelligent and grand, growing in wonder.
[1:29 - 1:40] Playful and childlike, light and funny, the first motif in a brighter form.
[1:40 - 1:49] The curious motif for the last time, ends on an unresolved open question chord that rings out.""",
}
if sys.argv[1] not in VERZIJE: sys.exit("nepoznata verzija, dozvoljeno: m1.wav, m2.wav")
T = VERZIJE[sys.argv[1]]
b = {"model": "lyria-4", "input": T, "response_format": {"type": "audio", "mime_type": "audio/wav"}}
q = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(b).encode(),
    {"Content-Type": "application/json", "Api-Revision": "2026-05-20", "x-goog-api-key": env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r = json.load(urllib.request.urlopen(q, timeout=110))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C = [c for s in r.get("steps", []) for c in s.get("content", [])]
a = [c for c in C if c.get("type") == "audio"]; print("\n".join(c.get("text", "")[:1500] for c in C if c.get("type") == "text"))
if not a: sys.exit("nema audija " + json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"), out.stat().st_size)
