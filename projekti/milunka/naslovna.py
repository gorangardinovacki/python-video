"""Naslovna 1080x1920; vazno je u 3:4 isecku (y 240..1680). Ne dira scenario.json."""
import json,os; from PIL import Image
src=open("film.py",encoding="utf-8").read(); g={}; exec(src[:src.index("# 1 --- krada")],g); Q,lik,med,MED,OKER,INK=[g[k] for k in("Q","lik","med","MED","OKER","INK")]
s=Q("naslovna",0,4,z1=-10); lik(s,"orden",2.45,0)
for i,n in enumerate(MED[:3]): med(s,n,(i-1.5)*.46,-.86,.74,0,rot=[-3,2,-2][i])
s.say("HEROINA KOJOJ SU",0,.1,1.08,.17); s.hit("UKRALI ORDENJE",0,.68,.27,rot=-2.5,maxw=1.6)
json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"build/x.mp4"},"style":{"grain":.035,"vignette":.26,"paper_edge":None,"background":"#12080A"},"scenes":[s.build()]},open("n.json","w",encoding="utf-8"))
from kolaz import resolve,render_frame
im=Image.fromarray(render_frame(resolve("n.json"),t=3)); os.remove("n.json"); im.save("out/naslovna-milunka.png"); c=im.crop((0,240,1080,1680)); S=Image.new("RGB",(1020,720),"#202024"); S.paste(im.resize((405,720)),(0,0)); S.paste(c.resize((450,600)),(420,60)); S.paste(c.resize((130,173)),(885,60)); S.save("build/naslovna.jpg")
