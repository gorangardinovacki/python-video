"""Snima naraciju preko Gemini TTS. python glas.py IZLAZ.wav tekst.txt GLAS"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
root = here.parents[2]
env = {}
for l in (root / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in l and not l.lstrip().startswith("#"):
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip("\"'")
out = here / sys.argv[1]
if out.exists(): sys.exit(f"{out} vec postoji, ne prepisujem")
text = (here.parent / (sys.argv[2] if len(sys.argv) > 2 else "naracija.txt")).read_text(encoding="utf-8")
VOICE = sys.argv[3] if len(sys.argv) > 3 else "Charon"
STYLE = ("warm, intimate storyteller telling a true-to-life family story, restrained emotion, slow unhurried pace, very clear and careful Serbian articulation, every word and every word ending fully pronounced, meaningful pauses between paragraphs, quoted lines spoken simply and quietly like an old couple talking, a light gentle smile at the horseshoes and nails, tender and hushed in the last lines"
    if VOICE == "Charon" else "a Serbian village mother in her fifties, very quiet, tired but full of love, calm, no sobbing, no theatrics, close and intimate, slow, very clear Serbian articulation, a long pause between the two sentences")
body = {
    "model": "gemini-3.8-flash-tts",
    # Stil ide u speech_metadata; sve sto je u "text" model procita naglas.
    "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
        "annotations": [{"type": "speech_metadata", "style": STYLE}]}]}],
    "response_format": {"type": "audio"},
    "generation_config": {"speech_config": [{"voice": VOICE}]},
}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
    json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": env["GEMINI_API_KEY"]})
try:
    r = json.load(urllib.request.urlopen(req, timeout=300))
except urllib.error.HTTPError as e:
    sys.exit(f"HTTP {e.code}: {e.read().decode()[:1500]}")
parts = [c for s in r.get("steps", []) for c in s.get("content", []) if c.get("type") == "audio"]
if not parts: sys.exit("nema audija: " + json.dumps(r)[:800])
print([(p.get("mime_type"), len(p["data"])) for p in parts])
out.write_bytes(base64.b64decode(parts[0]["data"]))
