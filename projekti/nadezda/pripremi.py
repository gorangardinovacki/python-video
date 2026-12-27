"""Pravi slike za sablon: isecak, podloga, dokument sa osvetljenim pasusom, oval, slike sa ivicom."""
import cv2, numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R=np.random.default_rng(4); F="assets/fonts/Roboto-Black.ttf"
# 1 portret: telo je puno, kosa ostaje meka
a=np.array(Image.open("img/portret.png")); H,W=a.shape[:2]
import os
if not os.path.exists("build/portret-maska.npy"): np.save("build/portret-maska.npy",a[...,3])
m0=np.load("build/portret-maska.npy").astype(np.float32)/255; k=W/850
P=np.array([(262,395),(200,438),(168,500),(168,590),(190,700),(236,785),(262,860),(292,925),(282,965),(290,1040),(340,1082),(376,1090),(405,1140),(440,1216),(530,1216),(590,1140),(700,1000),(800,872),(856,790),(856,570),(800,547),(735,541),(630,466),(600,400)])*k
b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[P.astype(np.int32)],255); b=cv2.GaussianBlur(b,(0,0),2.2).astype(np.float32)/255
y,x=np.mgrid[0:H,0:W]/k; m=np.maximum(m0,b); m=np.where(y>560,b,m); m=np.where(y>560,m,np.clip((m-.12)/.8,0,1))
g=a[...,0].astype(np.float32); g=np.clip((g-14)*1.16,0,255); g=g+.55*(g-cv2.GaussianBlur(g,(0,0),3)); g=np.clip(g+R.normal(0,5,g.shape),0,255)
Image.fromarray(np.dstack([g*1.0,g*.985,g*.95,m*255]).astype(np.uint8)).save("img/portret.png")
# 2 podloga: tamnocrveni stari papir sa linijama
def noise(w,h,s): return cv2.resize(R.normal(0,1,(h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
w,h=1440,2560; n=sum(noise(w,h,s)*q for s,q in((400,.5),(120,.35),(30,.2),(6,.12),(2,.10)))
yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/w,(yy-h*.42)/h); L=1.12-.85*r+n*.055
c=np.array([112,20,32],np.float32)*L[...,None]
for s,q in((60,9),(300,15)):
    li=((xx%s)<2)|((yy%s)<2); c+=li[...,None]*q*np.array([1,.75,.65])
f=np.abs(yy-h*.52-6*np.sin(xx/300)); c*= (1-.16*np.exp(-f/5))[...,None]; c+= (9*np.exp(-np.abs(f-9)/6))[...,None]
Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save("img/podloga.png")
# 3 dokument (izvor: sr.wikipedia.org, Nadezda Petrovic, prevedeno u latinicu)
ser=lambda s,b=0: ImageFont.truetype("C:/Windows/Fonts/"+("georgiab.ttf" if b else "georgia.ttf"),s)
dw,dh=1600,2300; p=Image.new("RGB",(dw,dh),"#F3EBDA"); d=ImageDraw.Draw(p); X=130; yk=130
d.text((X,yk),"VIKIPEDIJA",font=ser(54,1),fill="#8E1526"); d.line((X,yk+85,dw-X,yk+85),fill="#8E1526",width=5); yk+=150
d.text((X,yk),"Nadežda Petrović",font=ser(112,1),fill="#1b1714"); yk+=210
def par(t,s,bold=0,lh=1.5,col="#3b342e"):
    global yk
    f=ser(s,bold); row=""; y0=yk
    for q in t.split():
        if d.textlength(row+" "+q,font=f)>dw-2*X: d.text((X,yk),row,font=f,fill=col); yk+=int(s*lh); row=q
        else: row=(row+" "+q).strip()
    d.text((X,yk),row,font=f,fill=col); yk+=int(s*lh); return y0,yk
par("Od 1898. godine počinje školovanje u Minhenu u ateljeu Slovenca Antona Ažbea.",58); yk+=40
par("Već 1900. godine imala je prvu samostalnu izložbu u Beogradu.",58); yk+=50
q0,q1=par("Konzervativni kritičari za njena dela nisu imali pozitivne recenzije.",84,1,1.38,"#14100d"); yk+=60
par("Tada se u delu beogradske štampe termin impresionizam spominje sa porugom.",58); yk+=40
par("Godine 1901. započinje rad u ateljeu Julijusa Ekstera u Minhenu.",58); yk+=40
par("Godine 1903, 26. avgusta sa Delfom Ivanić i Savkom Subotić osniva humanitarno društvo Kolo srpskih sestara.",58)
t=np.asarray(p).astype(np.float32); t*=(1+sum(noise(dw,dh,s)*z for s,z in((300,.02),(40,.012),(2,.012))))[...,None]; t=np.clip(t,0,255).astype(np.uint8)
Image.fromarray(t).convert("RGBA").save("img/dokument.png")
q0-=34; q1+=22; hi=Image.fromarray(t[q0:q1,60:dw-60]).convert("RGBA"); hi.save("img/pasus.png")
import json; json.dump({"dw":dw,"dh":dh,"cx":.5,"cy":(q0+q1)/2/dh,"w":(dw-120)/dw,"h":(q1-q0)/dh},open("build/pasus.json","w"))
# 4 oval: kao mrlja boje, neravna ivica
def oval(name,col,W=1400,H=700):
    th=np.linspace(0,2*np.pi,400,endpoint=False); rr=1+.025*np.sin(3*th+1)+.018*np.sin(7*th)+.010*np.sin(17*th+2)
    im=Image.new("L",(W,H),0); ImageDraw.Draw(im).polygon([(W/2+W*.47*q*np.cos(z),H/2+H*.455*q*np.sin(z)) for q,z in zip(rr,th)],fill=255); im=im.filter(ImageFilter.GaussianBlur(1.3))
    st=cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=60,sigmaY=1.6); st/=st.std(); v=1+.05*st+.02*noise(W,H,3)
    Image.fromarray(np.dstack([np.clip(np.array(col)*v[...,None],0,255),np.asarray(im)]).astype(np.uint8)).save(f"img/{name}.png")
oval("oval",(222,150,38)); 
# 5 slike
for n,s in(("bolnica",2.2),("autoportret",1.8),("bozuri",1.8)):
    i=Image.open(f"izvor/{n}.jpg").convert("RGB"); i=i.crop((8,8,i.width-8,i.height-8)); i=i.resize((int(i.width*s),int(i.height*s)),3).filter(ImageFilter.UnsharpMask(2,60,2)); i.convert("RGBA").save(f"img/{n}.png")
    if n=="bolnica": i.convert("L").point(lambda v:int(v*.72)).convert("RGBA").save("img/bolnica-siva.png")
