"""Tabla kadrova jedne verzije.  python tabla.py A [udeo scene, podrazumevano .86] [scene,...]"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from kolaz import resolve, render_frame
V=sys.argv[1]; q=float(sys.argv[2]) if len(sys.argv)>2 else .86; only=sys.argv[3].split(",") if len(sys.argv)>3 else None
d=json.load(open(f"scenario-{V}.json",encoding="utf-8")); tl=resolve(f"scenario-{V}.json",scale=.5 if only else .28); a=0; F=[]
for s in d["scenes"]:
    if not only or s["id"] in only:
        for p in ([q] if not only else [.12,.35,.6,.92]): F.append((s["id"],a+(s["end"]-a)*p))
    a=s["end"]
im=[Image.fromarray(render_frame(tl,t=t)) for _,t in F]; w,h=im[0].size; c=8 if not only else 4; W=Image.new("RGB",(c*(w+4),-(-len(im)//c)*(h+4)))
for i,x in enumerate(im): W.paste(x,(i%c*(w+4),i//c*(h+4))); ImageDraw.Draw(W).text((i%c*(w+4)+4,i//c*(h+4)+h-14),f"{F[i][0]} {F[i][1]:.1f}",fill="yellow")
W.save(f"build/tabla-{V}{'-'+only[0] if only else ''}.jpg",quality=88)
