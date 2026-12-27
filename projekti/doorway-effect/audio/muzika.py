"""Muzika preko Gemini (Lyria 4) za doorway-effect, dve verzije.
Upotreba: python muzika.py m1.wav    ili    python muzika.py m2.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) < 2: sys.exit("upotreba: python muzika.py m1.wav | m2.wav")
out = here / sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env = dict(l.split("=", 1) for l in (here.parents[2] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))

VERZIJE = {
"m1.wav": """Instrumental only, no vocals, no choir. Underscore for a warm, clever short documentary about why we walk into a room and forget what we came for, 1 minute 36 seconds long. Muted felt piano, warm analog synth pulse, marimba, soft upright bass, light brushed percussion, solo viola for the emotional part. Modern documentary style. About 92 BPM, C minor, ending in E flat major. One simple memorable motif. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:10] Immediate hook: a curious, tiptoeing motif, puzzled and playful.
[0:10 - 0:18] A little uneasy and intimate, then a small bright surprise at 0:16.
[0:18 - 0:35] Light investigative pulse, marimba and bass, an experiment is running.
[0:35 - 0:43] It opens up: a wide, beautiful idea.
[0:43 - 0:59] Playful and precise, one soft door-like low hit at 0:46, then softer.
[0:59 - 1:14] A twist: the pulse returns stronger, layers pile up one by one until it is almost too much at 1:13.
[1:14 - 1:23] Everything falls away: solo viola and single piano notes, tender and kind.
[1:23 - 1:26] Almost silence, one held soft note.
[1:26 - 1:31] The main motif returns, warm and bright.
[1:31 - 1:36] Playful tiptoeing ending that stops with one short, funny, resolved plucked note.""",
"m2.wav": """Instrumental only, no vocals, no choir. Underscore for a warm, clever short documentary about why we walk into a room and forget what we came for, 1 minute 36 seconds long. Muted felt piano, warm analog synth pulse, marimba, soft upright bass, light brushed percussion, solo viola for the emotional part. Modern documentary style. About 92 BPM, C minor, hopeful ending in C major. One simple memorable motif. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:10] Immediate hook: a curious, tiptoeing motif, puzzled and playful.
[0:10 - 0:18] A little uneasy and intimate, then a small bright surprise at 0:16.
[0:18 - 0:35] Light investigative pulse, marimba and bass, an experiment is running.
[0:35 - 0:43] It opens up: a wide, beautiful idea.
[0:43 - 0:59] Playful and precise, one soft door-like low hit at 0:46, then softer.
[0:59 - 1:14] A twist: the pulse returns stronger, layers pile up one by one until it is almost too much at 1:13.
[1:14 - 1:23] Everything falls away: solo viola and single piano notes, tender and kind.
[1:23 - 1:26] Almost silence, one held soft note.
[1:26 - 1:31] The main motif returns, warm and bright.
[1:31 - 1:36] Playful tiptoeing ending that stops with one short, funny, resolved plucked note."""}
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
