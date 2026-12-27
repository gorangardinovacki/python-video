"""Naslovne A i B: krupan covek sa trakom. Naslov y 500..860 px (ispod ikonice videa), dole levo bez teksta."""
import json,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F="../../docs/skripte/fontovi/RobotoCondensed-Bold.ttf"; W,H=1080,1920
G=Image.open("../../docs/slike-dostupno/mreza-zelena-2-blaze-linije.jpg").convert("RGB").resize((W,H)); yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j]; v=np.clip(1.12-.42*(xx**2*.6+(yy-.1)**2),0,1.12)[...,None]
G=Image.fromarray(np.clip(np.asarray(G)*v,0,255).astype(np.uint8)).convert("RGBA"); M=Image.open("img/c/covek-traka.png").convert("RGBA"); S=Image.new("RGB",(1500,1000),"#202024")
def tekst(im,t,y,w,c="#F4F1F6",plo=None,rot=0,maxh=300):
    f=ImageFont.truetype(F,400); k=min(w/f.getlength(t),maxh/284); f=ImageFont.truetype(F,int(400*k)); cap=int(284*k); L=Image.new("RGBA",(W+200,cap+260),(0,0,0,0)); d=ImageDraw.Draw(L); cx=(W+200)//2; tw=f.getlength(t)
    if plo: d.rectangle((cx-tw/2-38,130-38-(.17*400*k if any(q in "ŽŠČĆĐ" for q in t) else 0),cx+tw/2+38,130+cap+38),fill=plo)
    d.text((cx,130+cap),t,font=f,fill=c,anchor="ms"); L=L.rotate(rot,Image.BICUBIC); s=Image.new("RGBA",L.size,(0,0,0,0)); s.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda q:int(q*.6))); im.alpha_composite(s.crop((94,0,94+W,L.height)),(0,y-118)); im.alpha_composite(L.crop((100,0,100+W,L.height)),(0,y-130)); return y+cap
for n,(a,b) in enumerate((("OVA IZJAVA","JE LAŽNA."),("ISTINA","ILI LAŽ?"))):
    im=G.copy(); h=2000; m=M.resize((int(h*M.width/M.height),h),Image.LANCZOS); x,y=(W-m.width)//2,950; s=Image.new("RGBA",m.size,(0,0,0,0)); s.putalpha(m.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda q:int(q*.55)))
    for o,(dx,dy) in ((s,(24,20)),(m,(0,0))): X,Y=x+dx,y+dy; im.alpha_composite(o.crop((max(0,-X),0,max(0,-X)+W-max(0,X),min(o.height,H-Y))),(max(0,X),Y))
    e=tekst(im,a,500,900,maxh=128); tekst(im,b,e+122,800,plo="#5B1A78",rot=2.5,maxh=128)
    im=im.convert("RGB"); im.save(f"out/naslovna-{'ab'[n]}.png"); q=im.copy(); d=ImageDraw.Draw(q); d.rectangle((840,270,1079,490),outline="red",width=5); d.rectangle((0,1520,560,1680),outline="red",width=5)
    S.paste(q.crop((0,240,1080,1680)).resize((600,800)),(n*750,0)); S.paste(im.crop((0,240,1080,1680)).resize((130,173)),(n*750+10,815))
S.save("build/naslovna.jpg",quality=92)
