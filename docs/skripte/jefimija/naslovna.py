"""Naslovna 1080x1920; vazno je u 3:4 isecku (y 240..1680). Ne dira scenario.json."""
import json,os; from PIL import Image
src=open("film.py",encoding="utf-8").read(); g={}; exec(src[:src.index("# ============ 1  udica")],g); Q,END=g["Q"],g["END"]
s=Q("naslovna",3,"majka-kapija",(-.10,-.30,-7.9),(-.10,-.30,-7.8)); s.sjaj(.22,.655,.6,.7); s.sjaj(.855,.65,.6,.7); s.zavesa(.8)
red=lambda t,y,f,k:(lambda f:s.rec(t,-g["wid"](t)*f/2,y,f,0,None,k,enter="cut",dur=0))(min(f,1.7/g["wid"](t)))
red("NIJE SMELA",.98,.33,"zlato"); red("SINU NA GROB",.70,.33,"krem")
json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"build/x.mp4"},"style":{"grain":.02,"vignette":.15,"paper_edge":None,"background":"#05070C"},"scenes":[s.build()]},open("n.json","w",encoding="utf-8"))
from kolaz import resolve,render_frame
import numpy as np
a=render_frame(resolve("n.json"),t=1).astype(np.float32)/255; a=np.clip(a**.82*1.06,0,1); im=Image.fromarray((a*255).astype(np.uint8)); os.remove("n.json"); im.save("out/naslovna-jefimija.png"); c=im.crop((0,240,1080,1680)); S=Image.new("RGB",(1020,720),"#202024"); S.paste(im.resize((405,720)),(0,0)); S.paste(c.resize((450,600)),(420,60)); S.paste(c.resize((130,173)),(885,60)); S.save("build/naslovna.jpg")
