"""Table za pregled: build/slike*.jpg. python tabla_slika.py [ID ...]"""
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
L=[x["id"] for x in json.load(open("slike.json",encoding="utf8"))["slike"] if os.path.exists(f"img/{x['id']}.png")]
if sys.argv[1:]: L=[i for i in L if i in sys.argv[1:]]
F=ImageFont.truetype("arial.ttf",20);N=12
for s in range(0,len(L),N):
    S=Image.new("RGB",(6*330,2*525),"#213E30");d=ImageDraw.Draw(S)
    for j,k in enumerate(L[s:s+N]):
        m=Image.open(f"img/{k}.png").convert("RGBA");m.thumbnail((324,490));S.paste(m,(j%6*330,j//6*525),m);d.text((j%6*330+6,j//6*525+494),k,fill="white",font=F)
    S.save(f"build/slike{s//N}.jpg",quality=88)
print(len(L),"slika")
