"""Muzika preko Gemini (Lyria 4) za paradoks-lazljivca, dve verzije.
Upotreba: python muzika.py m1.wav    ili    python muzika.py m2.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) < 2: sys.exit("upotreba: python muzika.py m1.wav | m2.wav")
out = here / sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env = dict(l.split("=", 1) for l in (here.parents[2] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))

VERZIJE = {
"m1.wav": """Instrumental only, no vocals, no choir. Underscore for an emotional short documentary about all the ancestors who had to survive so that you could exist, 1 minute 49 seconds long. Muted felt piano, warm analog synth pulse, marimba, soft upright bass, light brushed percussion, solo viola for the emotional part. Modern documentary style. About 92 BPM, C minor ending in E flat major. One simple memorable motif. Leaves space for a male narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:09] Immediate hook: a warm, grand but intimate motif, full of wonder.
[0:09 - 0:18] A light pulse begins, and it grows with every number: two, four, a thousand.
[0:18 - 0:31] Curious and scientific, playful marimba, light and airy.
[0:31 - 0:41] Big build-up: huge numbers, wide sound, then it opens up.
[0:41 - 0:50] Calm and surprising, softer.
[0:50 - 1:06] Ancient and mysterious, deep, warm, slow breathing pulse.
[1:06 - 1:19] A little humorous and folksy, light plucked bass and marimba.
[1:19 - 1:27] It becomes serious and strong, step by step, then tender on the last two seconds.
[1:27 - 1:33] Very quiet and intimate: solo viola and one piano note.
[1:33 - 1:36] Almost silence, one held soft note.
[1:36 - 1:46] The main motif returns, warm, bright and hopeful, major colour.
[1:46 - 1:49] A final warm resolved chord that rings out.""",
"m2.wav": """Instrumental only, no vocals, no choir. Underscore for an emotional short documentary about all the ancestors who had to survive so that you could exist, 1 minute 49 seconds long. Muted felt piano, warm analog synth pulse, marimba, soft upright bass, light brushed percussion, solo viola for the emotional part. Modern documentary style. About 92 BPM, C minor, hopeful ending in C major. One simple memorable motif. Leaves space for a male narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:09] Immediate hook: a warm, grand but intimate motif, full of wonder.
[0:09 - 0:18] A light pulse begins, and it grows with every number: two, four, a thousand.
[0:18 - 0:31] Curious and scientific, playful marimba, light and airy.
[0:31 - 0:41] Big build-up: huge numbers, wide sound, then it opens up.
[0:41 - 0:50] Calm and surprising, softer.
[0:50 - 1:06] Ancient and mysterious, deep, warm, slow breathing pulse.
[1:06 - 1:19] A little humorous and folksy, light plucked bass and marimba.
[1:19 - 1:27] It becomes serious and strong, step by step, then tender on the last two seconds.
[1:27 - 1:33] Very quiet and intimate: solo viola and one piano note.
[1:33 - 1:36] Almost silence, one held soft note.
[1:36 - 1:46] The main motif returns, warm, bright and hopeful, major colour.
[1:46 - 1:49] A final warm resolved chord that rings out.""",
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
