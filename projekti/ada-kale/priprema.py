"""Arhivske fotografije -> img/a/*.png (isecene od belih ivica) i *-bg.png (zamucena tamna podloga iste slike)."""
import os
from PIL import Image,ImageFilter,ImageEnhance
os.makedirs("img/a",exist_ok=True)
C={"16":(.005,.005,.995,.945),"54":(.02,.02,.98,.93),"53":(.045,.03,.985,.93),"28":(.005,.01,.995,.99),"17":(.01,.01,.99,.98),"23":(.012,.012,.985,.985),"10":(.01,.02,.99,.90),"15":(.01,.02,.99,.93),"13":(.03,.04,.745,.735),"50":(.01,.01,.985,.985),"19":(.01,.01,.99,.99),"01":(.01,.01,.985,.97)}
for k,(a,b,c,d) in C.items():
    m=Image.open(f"izvor/{k}.jpg").convert("RGB");w,h=m.size;m=m.crop((int(a*w),int(b*h),int(c*w),int(d*h)))
    if m.width<1700: q=1700/m.width;m=m.resize((1700,int(m.height*q)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,60,2))
    m=ImageEnhance.Contrast(m).enhance(1.06);m.save(f"img/a/{k}.png",compress_level=2)
    w,h=m.size;t=int(h*.62);x=(w-t)//2;g=m.crop((x,0,x+t,h)).resize((720,1161)).filter(ImageFilter.GaussianBlur(26));ImageEnhance.Brightness(ImageEnhance.Color(g).enhance(.8)).enhance(.38).save(f"img/a/{k}-bg.png")
for k in (1,2,3): m=Image.open(f"img/p-ptica{k}.png");m=m.crop(m.getchannel("A").getbbox());m.save(f"img/a/pt{k}.png");m.transpose(Image.FLIP_LEFT_RIGHT).save(f"img/a/pt{k}l.png")
m=Image.open("img/p-gnezdo.png");m=m.crop(m.getchannel("A").getbbox());ImageEnhance.Brightness(ImageEnhance.Color(m).enhance(.6)).enhance(.72).save("img/a/gnezdo.png")
# meke gornja i donja ivica trake; latice kruske (bele) i ruze (ruzicaste)
import numpy as np
for k in ("28","17","10","13","19","01"):
    m=Image.open(f"img/a/{k}.png").convert("RGB");h=m.height;y=np.arange(h)/h;a=np.clip(np.minimum(y,1-y)/.11,0,1);a=(a*a*(3-2*a)*255).astype(np.uint8);m.putalpha(Image.fromarray(np.repeat(a[:,None],m.width,1)));m.save(f"img/a/{k}-m.png",compress_level=2)
for i in range(12):
    q=np.asarray(Image.open(f"img/e/latica{i}.png").convert("RGBA")).astype(np.float32);l=q[...,:3].mean(2);v=l[q[...,3]>128];l=np.clip((l-np.percentile(v,2))/(np.ptp(np.percentile(v,[2,98]))+1),0,1)[...,None]
    for n,c0,c1 in(("b",(206,186,178),(255,250,244)),("r",(196,70,104),(250,170,188))): Image.fromarray(np.dstack([np.array(c0)*(1-l)+np.array(c1)*l,q[...,3]]).astype(np.uint8)).save(f"img/a/lat{n}{i}.png")
