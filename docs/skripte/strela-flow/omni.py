"""Video preko Gemini Omni. python omni.py IZLAZ.mp4 --slika X.png --prompt P.txt [--rez 360p|720p|1080p] [--s 15] [--ispravi ID]"""
import argparse,base64,io,json,pathlib,sys,time,urllib.request,urllib.error
from PIL import Image
H=pathlib.Path(__file__).resolve().parent
a=argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--slika"); a.add_argument("--prompt",required=True)
a.add_argument("--rez",default="360p"); a.add_argument("--s",type=int,default=15); a.add_argument("--ispravi"); a=a.parse_args()
out=pathlib.Path(a.out)
if out.exists(): sys.exit("vec postoji, ne prepisujem")
env=dict(l.split("=",1) for l in (H.parents[1] / ".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.lstrip().startswith("#"))
T=pathlib.Path(a.prompt).read_text(encoding="utf-8")
b={"model":"gemini-omni-1.2-flash","response_format":{"type":"video","aspect_ratio":"9:16","resolution":a.rez}}
if a.ispravi: b["previous_interaction_id"]=a.ispravi; b["input"]=T
else:
    f=io.BytesIO(); Image.open(a.slika).convert("RGB").save(f,"JPEG",quality=95)
    b["input"]=[{"type":"image","data":base64.b64encode(f.getvalue()).decode(),"mime_type":"image/jpeg"},{"type":"text","text":T}]
    b["response_format"]["duration"]=f"{a.s}s"; b["generation_config"]={"video_config":{"task":"image_to_video"}}
q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":env["GEMINI_API_KEY"].strip().strip("\"'")})
t=time.time()
try: r=json.load(urllib.request.urlopen(q,timeout=580))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read().decode()[:1500]}")
C=[c for s in r.get("steps",[]) for c in s.get("content",[]) or []]
v=[c for c in C if c.get("type")=="video" and c.get("data")]
print("id",r.get("id"),r.get("status"),f"{time.time()-t:.0f}s",json.dumps(r.get("usage"))[:500])
if not v: sys.exit("nema videa: "+json.dumps(r)[:1500])
out.parent.mkdir(exist_ok=True); out.write_bytes(base64.b64decode(v[-1]["data"]))
out.with_suffix(".json").write_text(json.dumps({"id":r.get("id"),"rez":a.rez,"s":a.s,"slika":a.slika,"ispravi":a.ispravi,"prompt":T},ensure_ascii=False,indent=1),encoding="utf-8")
print(out,out.stat().st_size)
