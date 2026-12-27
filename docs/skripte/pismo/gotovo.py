"""Provera gotovog MP4: ffprobe, crni/zamrznuti delovi, glasnoca i tabla kadrova IZ GOTOVOG FAJLA (sredina, kraj i prelazi scena)."""
import sys, json, subprocess, glob, re
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
v = sys.argv[1]; f = glob.glob(f"out/pismo-{v}-*.mp4")[0]
run = lambda *a: subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
p = json.loads(run("ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", f).stdout)
for s in p["streams"]: print(v, s["codec_type"], s["codec_name"], s.get("profile"), s.get("width"), s.get("height"), s.get("pix_fmt"), s.get("r_frame_rate"), s.get("color_space"), s.get("sample_rate"), s.get("nb_read_packets"), s.get("duration"))
print(v, "MB %.1f" % (int(p["format"]["size"]) / 1e6), "trajanje", p["format"]["duration"])
q = run("ffmpeg", "-hide_banner", "-nostats", "-xerror", "-i", f, "-vf", "scale=270:-2,blackdetect=d=0.2:pix_th=0.05,freezedetect=n=0.0006:d=1.2", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=1.5", "-f", "null", "-")
print(v, "dekodiranje kod", q.returncode)
for l in q.stderr.splitlines():
    if re.search(r"black_start|freeze_(start|dur)|silence_(start|end)", l): print(v, "  ", l.split("] ")[-1])
print(v, " | ".join(x.strip() for x in q.stderr.splitlines()[-14:] if re.search(r"I:|Peak:", x)))
sc = json.load(open(f"scenario-{v}.json", encoding="utf-8"))["scenes"]; T = []; t = 0
for i, s in enumerate(sc):
    d = s["end"] - t if "end" in s else s.get("duration", 97 - t)
    T += [(t + .10, s["id"] + " prelaz"), (t + d * .60, s["id"])] ; t += d
T.append((float(p["streams"][0]["duration"]) - .05, "poslednji"))
def grab(x):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{x[0]:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=236:420", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    im = np.frombuffer(r, np.uint8).reshape(420, 236, 3).copy() if len(r) == 420 * 236 * 3 else np.zeros((420, 236, 3), np.uint8)
    cv2.putText(im, f"{x[1]} {x[0]:.1f}", (4, 414), 0, .38, (0, 255, 255), 1, cv2.LINE_AA); return im
with ThreadPoolExecutor(4) as ex: G = list(ex.map(grab, T))
while len(G) % 10: G.append(np.zeros_like(G[0]))
cv2.imwrite(f"build/gotovo-{v}.jpg", np.vstack([np.hstack(G[i:i + 10]) for i in range(0, len(G), 10)]), [1, 88])
