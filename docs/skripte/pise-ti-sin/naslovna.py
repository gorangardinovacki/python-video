"""Naslovna 1080x1920; vazno je u 3:4 isecku (y 240..1680). Ne dira scenario.json."""
import json,os,numpy as np; from PIL import Image
from elementi import *
s=Q("naslovna",3,"cita-lice",(0,-.02,-9.7),(0,-.02,-9.6)); s.sjaj(.925,.82,1.0,.6); s.zavesa(.6)
red=lambda t,y,f,k:(lambda f:s.rec(t,-wid(t)*f/2,y,f,0,None,k,enter="cut",dur=0))(min(f,1.72/wid(t)))
red("LAGAO JE ŽENU",1.0,.33,"krem"); red("DA BI JE SPASAO",.745,.33,"zlato")
json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"build/x.mp4"},"style":{"grain":.02,"vignette":.12,"paper_edge":None,"background":"#060504"},"scenes":[s.build()]},open("n.json","w",encoding="utf-8"))
from kolaz import resolve,render_frame
a=render_frame(resolve("n.json"),t=1).astype(np.float32)/255; im=Image.fromarray((np.clip(a**.9*1.04,0,1)*255).astype(np.uint8)); os.remove("n.json"); im.save("out/naslovna-pise-ti-sin.png"); c=im.crop((0,240,1080,1680)); S=Image.new("RGB",(1020,720),"#202024"); S.paste(im.resize((405,720)),(0,0)); S.paste(c.resize((450,600)),(420,60)); S.paste(c.resize((130,173)),(885,60)); S.save("build/naslovna.jpg")
