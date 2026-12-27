"""Slike i glas za ceo film (posle pripremi.py)."""
import cv2,numpy as np,wave
from PIL import Image,ImageFilter,ImageDraw
def save(i,n):
    i.convert("RGBA").save(f"img/{n}.png",compress_level=3); g=np.asarray(i.convert("L")).astype(float)*.62; Image.fromarray(np.dstack([g,g*.98,g*.95]).astype(np.uint8)).convert("RGBA").save(f"img/{n}-s.png",compress_level=3)
def sq(i,n,s=560):
    w,h=i.size; m=min(w,h); save(i.crop(((w-m)//2,(h-m)//2,(w+m)//2,(h+m)//2)).resize((s,s),3).filter(ImageFilter.UnsharpMask(1.5,50,2)),"q-"+n)
import pathlib
for k in [f"p{i}" for i in range(1,18)]+["bozuri","bolnica","autoportret"]:
    f=pathlib.Path(f"izvor/{k}.jpg")
    if not f.exists(): continue
    i=Image.open(f).convert("RGB"); c=.035 if k=="p2" else .014; w,h=i.size; i=i.crop((int(w*c),int(h*c),int(w*(1-c)),int(h*(1-c)))); sq(i,k)
    if k[0]=="p": s=1300/max(i.size); save(i.resize((int(i.width*s),int(i.height*s)),3).filter(ImageFilter.UnsharpMask(1.5,50,2)),k)
g=np.asarray(Image.open("img/podloga.png").convert("RGB")).astype(float)@[.5,.3,.2]; Image.fromarray(np.dstack([g*.95,g*.98,g*1.04]).astype(np.uint8)).save("img/podloga-s.png")
a=np.array(Image.open("img/sveca.png").convert("RGBA")); g=a[...,:3]@[.3,.5,.2]; b=a.copy(); b[...,:3]=(g*.55)[...,None]; ys=np.where(a[...,3].max(1)>40)[0]; y0,y1=ys[0],ys[-1]
wd=(a[...,3]>120).sum(1); full=np.median(wd[(y0+y1)//2:y1-50]); cut=next(y for y in range(y0,y1) if wd[y]>full*.8); b[:max(y0,cut-int((cut-y0)*.18)),:,3]=0; Image.fromarray(b).save("img/sveca-0.png")
W,H=1400,1400; y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; r=np.clip(1-np.hypot(x,y),0,1)**2; Image.fromarray(np.dstack([np.full((H,W),255),np.full((H,W),206),np.full((H,W),130),r*255]).astype(np.uint8)).save("img/sjaj.png")
f=wave.open("audio/v2.wav"); sr=f.getframerate(); d=np.frombuffer(f.readframes(f.getnframes()),np.int16); c=int(67.25*sr); o=np.concatenate([d[:c],np.zeros(int(1.8*sr),np.int16),d[c:]])
v=wave.open("audio/naracija.wav","wb"); v.setnchannels(1); v.setsampwidth(2); v.setframerate(sr); v.writeframes(o.tobytes()); print(len(o)/sr)
