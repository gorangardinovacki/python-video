"""Pregledne tabele svih slika i provera providnosti. Izlaz: build/pregled-*.jpg"""
import json, pathlib, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
H=pathlib.Path(__file__).resolve().parent; L=json.loads((H/"slike.json").read_text(encoding="utf-8"))["slike"]
F=ImageFont.truetype("arialbd.ttf",22)
def one(x):
    p=H/"img"/(x["id"]+".png")
    if not p.exists(): return x,None,"NEMA FAJLA"
    im=Image.open(p); n=""
    if x["vrsta"]!="pozadina":
        if im.mode!="RGBA": n="NEMA ALFA"
        else:
            a=np.array(im)[...,3]; z=(a<8).mean(); e=[(a[0]>40).mean(),(a[:,0]>40).mean(),(a[:,-1]>40).mean()]
            if z<.08: n=f"malo providnog {z:.2f}"
            n+="".join(f" {k}-ivica {v:.2f}" for k,v in zip(("gore","levo","desno"),e) if v>.02)
    s=im.size; im=im.convert("RGBA"); im.thumbnail((300,400)); return x,im,f"{n}".strip() or None
def tab(name,xs,cols=8):
    with ThreadPoolExecutor(6) as p: R=list(p.map(one,xs))
    rows=-(-len(R)//cols); W=Image.new("RGB",(cols*250,rows*400),(120,130,150)); d=ImageDraw.Draw(W)
    for i,(x,im,n) in enumerate(R):
        c=(i%cols*250,i//cols*400)
        if im is not None: im.thumbnail((244,370)); W.paste(im,(c[0]+3,c[1]+28),im)
        d.text((c[0]+4,c[1]+2),x["id"],fill="white",font=F)
        if n: print(x["id"],n)
    W.save(H/"build"/f"pregled-{name}.jpg",quality=86)
g=lambda *v:[x for x in L if x["vrsta"] in v]
lk,po,pr=g("lik"),g("pozadina"),g("predmet")
tab("likovi-1",lk[:18],6); tab("likovi-2",lk[18:],6); tab("pozadine-1",po[:21],7); tab("pozadine-2",po[21:],7); tab("predmeti",pr,7)
