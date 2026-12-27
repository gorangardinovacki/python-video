"""Svi isecci na nasoj zelenoj mrezi: build/pregled-slika.jpg. Cisti i jedva vidljive mrlje oko isecka -> img/c/."""
import json,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
os.makedirs("img/c",exist_ok=True)
L=["covek-traka"]+[x["id"] for x in json.load(open("slike.json",encoding="utf8"))["slike"]]
G=Image.open("../../docs/slike-dostupno/mreza-zelena-2-blaze-linije.jpg").convert("RGB")
W,H=6*330,5*360; S=Image.new("RGB",(W,H)); [S.paste(G,(x,y)) for x in range(0,W,G.width) for y in range(0,H,G.height)]
d=ImageDraw.Draw(S);F=ImageFont.truetype("../../docs/skripte/fontovi/RobotoCondensed-Bold.ttf",22)
for i,k in enumerate(L):
    m=Image.open(("izvor/" if i==0 else "img/")+k+".png").convert("RGBA"); a=np.array(m); al=a[...,3].astype(float)
    a[...,3]=np.clip((al-50)/(235-50)*255,0,255); m=Image.fromarray(a); m=m.crop(m.getchannel("A").getbbox()); m.save(f"img/c/{k}.png")
    m.thumbnail((310,315)); x,y=i%6*330,i//6*360; S.paste(m,(x+(330-m.width)//2,y+(320-m.height)),m); d.text((x+165,y+340),k,fill="#C7D8E5",font=F,anchor="mm")
S.save("build/pregled-slika.jpg",quality=90); print(len(L))
