"""Slike: prvo VNAIPRO (gpt-image-2), pa ChatGPT (OpenAI) API, pa APIMaster. Upotreba: python slike.py [ID ...]   bez ID: sve sto nedostaje.
python slike.py --provera   proveri kljuceve, ne pravi sliku i ne trosi kredit.
Spisak je u slike.json: id, vrsta (lik|pozadina|predmet|list), prompt, ref. Postojeci fajl se nikad ne prepisuje."""
import base64, concurrent.futures as cf, json, pathlib, sys, time, urllib.request, urllib.error, uuid, warnings
warnings.filterwarnings("ignore")
H = pathlib.Path(__file__).resolve().parent
env = {}
for l in (H.parents[1] / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in l and not l.lstrip().startswith("#"):
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip("\"'")
# Redosled je bitan: prvo ChatGPT (OpenAI), pa APIMaster ako prvi ne moze (nema kljuca, kredita, mreze...).
SERVISI = [(n, u.rstrip("/"), k) for n, u, k in (
    ("VNAIPRO", (env.get("VNAIPRO_BASE_URL") or "https://apikey.vnaipro.app").rstrip("/") + "/v1", env.get("VNAIPRO_API_KEY")),
    ("OpenAI", env.get("OPENAI_BASE_URL") or "https://api.openai.com/v1", env.get("OPENAI_API_KEY")),
    ("APIMaster", env.get("APIMASTER_BASE_URL") or "https://apimaster.ai/v1", env.get("APIMASTER_API_KEY"))) if k]
PAUZA = 6
MODEL = "gpt-image-2.6-sunburst"
MODELI = {"VNAIPRO": "gpt-image-2"}
cfg = json.loads((H / "slike.json").read_text(encoding="utf-8"))
def put(x): return H / ("ref" if x["vrsta"] == "list" else "img") / (x["id"] + ".png")
def gen(x):
    out = put(x)
    if out.exists(): return x["id"], "postoji"
    f = {"model": MODEL, "prompt": cfg["stil"][x["vrsta"]] + "\n\n" + x["prompt"], "n": "1", "quality": "medium", "output_format": "png",
         "size": x.get("size") or ("1536x1024" if x["vrsta"] == "list" else "1024x1536"),
         "background": "transparent" if x["vrsta"] in ("lik", "predmet") else "opaque"}
    hd = {"User-Agent": "python-client"}
    if x.get("ref"):
        b = uuid.uuid4().hex; body = b""
        for k, v in f.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for r in x["ref"]:
            body += f'--{b}\r\nContent-Disposition: form-data; name="image[]"; filename="{r}.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + (H / "ref" / (r + ".png")).read_bytes() + b"\r\n"
        body += f"--{b}--\r\n".encode(); hd["Content-Type"] = "multipart/form-data; boundary=" + b; ep = "/images/edits"
    else:
        f["n"] = 1; body = None; hd["Content-Type"] = "application/json"; ep = "/images/generations"
    greske = []
    for ime, url, kljuc in SERVISI:
        if not x.get("ref"): body = json.dumps({**f, "model": MODELI.get(ime, MODEL)}).encode()
        elif ime in MODELI: continue   # slike po uzoru jos nisu probane na VNAIPRO
        for k in range(3):
            t = time.time()
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(url + ep, body, {**hd, "Authorization": "Bearer " + kljuc}), timeout=280)); d = r["data"][0]
                raw = base64.b64decode(d["b64_json"]) if d.get("b64_json") else urllib.request.urlopen(urllib.request.Request(d["url"], headers={"User-Agent": "python-client"}), timeout=120).read()
                if f["background"] == "transparent" and not providna(raw): m = "bez providne pozadine"; break
                out.parent.mkdir(exist_ok=True); out.write_bytes(raw)
                return x["id"], f"ok {ime} {time.time()-t:.0f}s {len(raw)//1024}KB {r.get('usage') or ''}" + (f"  [preskoceno: {' | '.join(greske)}]" if greske else "")
            except urllib.error.HTTPError as e:
                txt = e.read().decode(errors="replace"); m = f"HTTP {e.code} {poruka(txt)}"
                # Odbijen sadrzaj se ne salje drugom servisu: menja se scena, ne zaobilazi se zabrana.
                if e.code == 400 and any(w in txt.lower() for w in ("moderation", "safety", "content_policy")): return x["id"], f"ODBIJENO {ime} {m}"
                if e.code not in (429, 500, 502, 503, 504, 524) or "credit" in txt or "quota" in txt: break
            except Exception as e: m = type(e).__name__ + " " + str(e)[:200]
            if k < 2: time.sleep(PAUZA * (k + 1))
        greske.append(f"{ime}: {m}")
    return x["id"], "GRESKA " + (" | ".join(greske) or "nema nijednog kljuca u .env")
def providna(raw):
    from PIL import Image; import io
    i = Image.open(io.BytesIO(raw)); return i.mode == "RGBA" and i.getchannel("A").getextrema()[0] == 0
def poruka(txt):
    """Samo sifra greske: poruka servisa ume da sadrzi deo kljuca."""
    try: e = json.loads(txt)["error"]; return str(e.get("code") or e.get("type"))
    except Exception: return ""
def provera():
    for ime, url, kljuc in SERVISI:
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url + "/models", headers={"Authorization": "Bearer " + kljuc, "User-Agent": "python-client"}), timeout=30))
            print(ime, "kljuc radi,", MODELI.get(ime, MODEL), "dostupan" if any(m.get("id") == MODELI.get(ime, MODEL) for m in r.get("data", [])) else "NIJE na spisku modela")
        except urllib.error.HTTPError as e: print(ime, "HTTP", e.code, poruka(e.read().decode(errors="replace")))
        except Exception as e: print(ime, type(e).__name__)
    if not any(n == "OpenAI" for n, *_ in SERVISI): print("OpenAI: OPENAI_API_KEY je prazan u .env")
if __name__ == "__main__":
    if "--provera" in sys.argv: sys.exit(provera())
    ids = set(sys.argv[1:]); L = [x for x in cfg["slike"] if not ids or x["id"] in ids]
    with cf.ThreadPoolExecutor(8) as p:
        for j in cf.as_completed([p.submit(gen, x) for x in L]): print(*j.result(), flush=True)
