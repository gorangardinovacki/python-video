"""Naslovne A i B, 1080x1920. Naslov u y 500..860 px: ispod ikonice videa, iznad odraza; dole levo prazno. Ne dira scenario.json."""
import json,os; from PIL import Image,ImageDraw
from kolaz import resolve,render_frame
import numpy as np
src=open("film.py",encoding="utf-8").read(); S=Image.new("RGB",(1500,1000),"#202024"); X=0
for v,cx in(("a",.0),("b",-.05)):
    g={}; exec(src[:src.index("# ============ 1  oprostaj")],g); s=g["Q"]("naslovna",3,f"n-{v}",(cx,0,-9.6),(cx,0,-9.59))
    red=lambda t,y,f,k:(lambda f:s.rec(t,-g["wid"](t)*f/2,y,f,0,None,k,enter="cut",dur=0,z=-1.5))(min(f,1.74/g["wid"](t)))
    red("OSTRVO",.51,.50,"krem"); red("KOJEG VIŠE NEMA",.20,.34,"zlato")
    f=f"n-{v}.json"; json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"build/x.mp4"},"style":{"grain":.02,"vignette":.1,"paper_edge":None,"background":"#05070C"},"scenes":[s.build()]},open(f,"w",encoding="utf-8"))
    a=render_frame(resolve(f),t=1).astype(np.float32)/255; os.remove(f); im=Image.fromarray((np.clip(a**.78*1.06,0,1)*255).astype(np.uint8)); im.save(f"out/naslovna-{v}.png")
    q=im.copy(); d=ImageDraw.Draw(q); d.rectangle((840,270,1079,490),outline="red",width=5); d.rectangle((0,1520,560,1680),outline="red",width=5)
    S.paste(q.crop((0,240,1080,1680)).resize((600,800)),(X,0)); S.paste(im.crop((0,240,1080,1680)).resize((130,173)),(X+10,815)); X+=750
S.save("build/naslovna.jpg",quality=92)
