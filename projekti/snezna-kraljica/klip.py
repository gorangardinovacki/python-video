"""Klipovi preko Higgsfield CLI. python klip.py k01 k02 ...   Postojeci klip se ne pravi ponovo; neuspeh se ne ponavlja sam."""
import concurrent.futures as cf, json, pathlib, re, shutil, subprocess, sys, urllib.request
H = pathlib.Path(__file__).resolve().parent; K = H / "klipovi"; K.mkdir(exist_ok=True)
C = json.loads((H / "klipovi.json").read_text(encoding="utf-8")); HF = shutil.which("higgsfield.cmd") or shutil.which("higgsfield")
def radi(i):
    out = K / f"{i}.mp4"; x = C["klipovi"][i]
    if out.exists() or (K / f"{i}.json").exists(): return i, "vec poslat, preskacem"
    m = x.get("model", "kling3_0_turbo")
    a = [HF, "generate", "create", m, "--start-image", str(H / "img" / (x["slika"] + ".png")), "--aspect_ratio", "9:16", "--resolution", "1080p",
         "--duration", "5", "--prompt", x["prompt"] + " " + C["zajedno"], "--wait", "--wait-timeout", "25m", "--json"]
    if m == "kling4_0": a += ["--mode", "image-to-video"]
    if x.get("kraj"): a += ["--end-image", str(H / "img" / (x["kraj"] + ".png"))]
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (K / f"{i}.json").write_text(r.stdout or "", encoding="utf-8"); (K / f"{i}.log").write_text(r.stderr or "", encoding="utf-8")
    u = re.search(r'https://[^"\s]+\.mp4[^"\s]*', r.stdout or "")
    if not u: return i, f"GRESKA {r.returncode} {(r.stderr or r.stdout)[-400:]}"
    out.write_bytes(urllib.request.urlopen(urllib.request.Request(u[0].replace("\\u0026", "&"), headers={"User-Agent": "python-client"}), timeout=180).read())
    return i, f"ok {out.stat().st_size // 1024} KB"
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(1) as p:
        for j in cf.as_completed([p.submit(radi, i) for i in sys.argv[1:]]): print(*j.result(), flush=True)
