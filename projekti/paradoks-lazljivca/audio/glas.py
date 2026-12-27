"""Snima naraciju preko Gemini TTS. v1/v2 = Charon, v3 = zenski (Sulafat). Upotreba: python glas.py v1.wav"""
import base64, json, pathlib, sys, urllib.request, urllib.error
here = pathlib.Path(__file__).resolve().parent
root = here.parents[2]
env = {}
for l in (root / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in l and not l.lstrip().startswith("#"):
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip("\"'")
out = here / sys.argv[1]
if out.exists(): sys.exit(f"{out} vec postoji, ne prepisujem")
GLAS_NACIN = {
    "v1": ("Charon", "calm, warm, intelligent narrator, moderate steady pace"),
    "v2": ("Charon", "warm, engaging storyteller speaking to one listener, natural lively intonation, moderate pace"),
    "v3": ("Sulafat", "warm, sincere female storyteller, natural intonation, unhurried pace"),
}
V = pathlib.Path(sys.argv[1]).stem[:2]
GLAS_NACIN["v4"], GLAS_NACIN["v5"] = GLAS_NACIN["v2"], GLAS_NACIN["v3"]   # v4 = v2, v5 = v3, ime ispravljeno u Filit
GLAS_NACIN["v6"] = GLAS_NACIN["v7"] = GLAS_NACIN["v2"]
GLAS, NACIN = GLAS_NACIN.get(V, GLAS_NACIN["v3"])   
text = (here.parent / "naracija.txt").read_text(encoding="utf-8")
STYLE = NACIN + ("; native Serbian speaker from Belgrade, standard Serbian ekavian pronunciation and accent, no foreign accent; "
    "very clear careful articulation, every word and every word ending fully pronounced, no swallowed sounds; "
    "full, present, evenly projected voice from the first word to the last; never whispering, never breathy, never hushed, "
    "volume does not drop at the ends of sentences or in emotional parts; emotion comes from warmth and pauses, not from a quieter voice; "
    "a clear pause between paragraphs")
STYLE += "; tone of an intriguing riddle told to a friend, slightly playful, slower and heartfelt in the part about the poet Filit; the name Filit is stressed on the first syllable, FEE-leet, with a clearly pronounced final t and no vowel after it; Kosa is KOH-sah; Gedel is GEH-del"
body = {
    "model": "gemini-3.8-flash-tts",
    # Stil ide u speech_metadata; sve sto je u "text" model procita naglas.
    "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
        "annotations": [{"type": "speech_metadata", "style": STYLE}]}]}],
    "response_format": {"type": "audio"},
    "generation_config": {"speech_config": [{"voice": GLAS}]},
}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
    json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": env["GEMINI_API_KEY"]})
try:
    r = json.load(urllib.request.urlopen(req, timeout=170))
except urllib.error.HTTPError as e:
    sys.exit(f"HTTP {e.code}: {e.read().decode()[:1500]}")
parts = [c for s in r.get("steps", []) for c in s.get("content", []) if c.get("type") == "audio"]
if not parts: sys.exit("nema audija: " + json.dumps(r)[:800])
print([(p.get("mime_type"), len(p["data"])) for p in parts])
out.write_bytes(base64.b64decode(parts[0]["data"]))
