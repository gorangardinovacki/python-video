"""Muzika preko Gemini (Lyria 4) za ada-kale, dve verzije.
Upotreba: python muzika.py m1.wav    ili    python muzika.py m2.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) < 2: sys.exit("upotreba: python muzika.py m1.wav | m2.wav")
out = here / sys.argv[1]
if out.exists(): sys.exit("vec postoji")
env = dict(l.split("=", 1) for l in (here.parents[2] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))

# m1: klavir, violoncelo i ney. m2: kanun/oud, klarinet i gudaci.
VERZIJE = {
"m1.wav": """Instrumental only, no vocals, no choir. An emotional cinematic underscore about a small Turkish island in the Danube that was flooded forever, 2 minutes 4 seconds long. Felt piano, solo cello, breathy ney flute, soft string section, a little frame drum. Slow, about 70 BPM, D minor with a light Ottoman-Balkan colour, ending in D major. One simple, memorable, longing melody returns throughout. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:08] Intimate and sad farewell: a few single notes, very sparse.
[0:08 - 0:19] Mysterious: a wide, low, calm river; the theme appears for the first time.
[0:19 - 0:39] A gentle oriental-Balkan pulse begins, curious and slightly ironic.
[0:39 - 0:49] Warm and lively bazaar life, light hand percussion, sunny, the fullest rhythm of the piece.
[0:49 - 0:54] Magical and childlike: the rhythm stops, a few sparkling high notes like fireflies.
[0:54 - 1:08] It darkens: low strings, tension, the rhythm is gone.
[1:08 - 1:27] Sorrowful departure: the theme, slow and tender, very emotional from 1:15.
[1:27 - 1:36] Low, heavy, rising tension, like water slowly coming.
[1:36 - 1:42] Heartbreaking climax: the theme played high and alone, then it breaks off.
[1:42 - 1:45] Near silence: only one very quiet held note.
[1:45 - 1:54] A single fragile instrument, nostalgic.
[1:54 - 2:04] Warm, consoling return of the theme in a major key, the final chord rings out and fades.""",
"m2.wav": """Instrumental only, no vocals, no choir. A nostalgic Balkan-Ottoman chamber piece about a small Turkish island in the Danube that was flooded forever, 2 minutes 4 seconds long. Qanun, oud, warm clarinet in a sevdah mood, soft strings, light darbuka. Slow, about 74 BPM, E minor hijaz colour, ending in E major. One simple, memorable, longing clarinet melody returns throughout. Leaves space for a female narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:08] Intimate and sad farewell: a few single notes, very sparse.
[0:08 - 0:19] Mysterious: a wide, low, calm river; the theme appears for the first time.
[0:19 - 0:39] A gentle oriental-Balkan pulse begins, curious and slightly ironic.
[0:39 - 0:49] Warm and lively bazaar life, light hand percussion, sunny, the fullest rhythm of the piece.
[0:49 - 0:54] Magical and childlike: the rhythm stops, a few sparkling high notes like fireflies.
[0:54 - 1:08] It darkens: low strings, tension, the rhythm is gone.
[1:08 - 1:27] Sorrowful departure: the theme, slow and tender, very emotional from 1:15.
[1:27 - 1:36] Low, heavy, rising tension, like water slowly coming.
[1:36 - 1:42] Heartbreaking climax: the theme played high and alone, then it breaks off.
[1:42 - 1:45] Near silence: only one very quiet held note.
[1:45 - 1:54] A single fragile instrument, nostalgic.
[1:54 - 2:04] Warm, consoling return of the theme in a major key, the final chord rings out and fades.""",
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
