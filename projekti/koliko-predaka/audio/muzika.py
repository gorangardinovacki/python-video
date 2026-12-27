"""Muzika preko Gemini (Lyria 4) za koliko-predaka, dve verzije.
Upotreba: python muzika.py m1.wav    ili    python muzika.py m2.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) < 2: sys.exit("upotreba: python muzika.py m1.wav | m2.wav")
out = here / sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env = dict(l.split("=", 1) for l in (here.parents[2] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))

# m1: klasična, topla, gudači i klavir. m2: moderna, marimba i kalimba, ritmičnija.
VERZIJE = {
"m1.wav": """Instrumental only, no vocals, no choir. A warm, curious and emotional cinematic underscore for a short explainer about family and ancestry, 1 minute 35 seconds long. Solo felt piano, soft cello and light pizzicato strings, later a gentle full string section. Moderate, about 84 BPM, D minor, ending in D major. One simple, memorable four-note motif returns throughout. Sparse and intimate in the quiet parts, leaves space for a narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:06] Intro: a single piano note and a soft cello drone; a question hangs in the air.
[0:06 - 0:24] Gentle expanding pulse as the numbers grow: pizzicato strings, the motif rising step by step.
[0:24 - 0:33] Calm and thoughtful: sparse piano and a low pulse.
[0:33 - 0:57] Wonder: the strings open up, the motif in full, warm and majestic.
[0:57 - 1:10] Tender and human: soft piano and cello, a lullaby-like phrase.
[1:10 - 1:21] Rising emotion, then it falls away to a single low note.
[1:21 - 1:24] Near silence: one last note rings out and fades.
[1:24 - 1:35] Warm strings return in D major, hopeful and grateful, the final chord rings and fades.""",
"m2.wav": """Instrumental only, no vocals, no choir. A modern, warm and curious underscore for a short educational story about ancestry, 1 minute 35 seconds long. Marimba and kalimba, soft warm synth pads, light pizzicato strings, later a gentle piano. Moderate, about 96 BPM, A minor ending in A major. One bright, five-note marimba motif returns throughout. Rhythmic but airy, with space for a narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:06] Intro: a marimba plays the motif alone; a soft synth pad rises beneath it.
[0:06 - 0:24] Playful counting pulse, the kalimba adds one note for each generation.
[0:24 - 0:33] Mysterious and calm: pads and a low pulse, the rhythm thins out.
[0:33 - 0:57] Wonder: the full motif on marimba and strings, bright and open.
[0:57 - 1:10] Warm and human: a gentle piano melody over soft pads.
[1:10 - 1:21] Builds with feeling, then drops away to one low synth note.
[1:21 - 1:24] Near silence: one last marimba note rings out and fades.
[1:24 - 1:35] Bright return in A major: pizzicato strings and piano, hopeful and grateful, ending on a warm chord that fades.""",
}
if sys.argv[1] not in VERZIJE: sys.exit("nepoznata verzija, dozvoljeno: m1.wav, m2.wav")
T = VERZIJE[sys.argv[1]]
b = {"model": "lyria-4", "input": T, "response_format": {"type": "audio", "mime_type": "audio/wav"}}
q = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(b).encode(),
    {"Content-Type": "application/json", "Api-Revision": "2026-05-20", "x-goog-api-key": env["GEMINI_API_KEY"].strip().strip("\"'")})
try: r = json.load(urllib.request.urlopen(q, timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1200]}")
C = [c for s in r.get("steps", []) for c in s.get("content", [])]
a = [c for c in C if c.get("type") == "audio"]; print("\n".join(c.get("text", "")[:1500] for c in C if c.get("type") == "text"))
if not a: sys.exit("nema audija " + json.dumps(r)[:500])
out.write_bytes(base64.b64decode(a[-1]["data"])); print(a[-1].get("mime_type"), out.stat().st_size)
