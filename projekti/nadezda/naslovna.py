"""Naslovna 1080x1920; sve vazno je u 3:4 isecku (y 240..1680)."""
import json,os; from PIL import Image; import film; from film import *
s=Q("naslovna",0,4,z1=-10); s.L[0]["shadow"]=False
s.pic("autoportret",(-.44,-.50),1.75,0,rot=-6,z=1.5); s.por(0,2.36,y=-.02)
s.say("NJENE SLIKE:",0,.1,1.08,.21); s.hit("„BEZ SMISLA“",0,.64,.36,rot=-3)
json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"build/x.mp4"},"style":film.doc["style"],"scenes":[s.build()]},open("n.json","w",encoding="utf-8"))
from kolaz import resolve,render_frame
im=Image.fromarray(render_frame(resolve("n.json"),t=3)); os.remove("n.json"); im.save("out/naslovna-nadezda.png"); c=im.crop((0,240,1080,1680)); S=Image.new("RGB",(1020,720),"#202024"); S.paste(im.resize((405,720)),(0,0)); S.paste(c.resize((450,600)),(420,60)); S.paste(c.resize((130,173)),(885,60)); S.save("build/naslovna.jpg")
