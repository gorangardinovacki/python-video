"""Sprajtovi (svetlo, magla, kisa, pepeo, latice), crno-bele verzije sa crvenom i ljubicastom, razglednice."""
import pathlib, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; I=H/"img"; E=I/"e"; rng=np.random.default_rng(5)
FT=lambda s: ImageFont.truetype(str(H/"assets/fonts/Roboto-Black.ttf"),s)
def save(name,rgb,a):
    a=np.clip(a,0,1); a=np.clip(a+rng.uniform(-.5,.5,a.shape)/255*((a>.004)&(a<.99)),0,1)
    c=np.empty(a.shape+(3,)); c[:]=rgb; Image.fromarray(np.dstack([c,a*255]).astype(np.uint8)).save(E/f"{name}.png",compress_level=3)
def noise(h,w,s,oct=5):
    o=np.zeros((h,w))
    for k in range(oct):
        q=max(2,int(s*2**k)); g=rng.random((max(2,int(q*h/w))+2,q+2)).astype(np.float32); o+=cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)*.5**k
    return (o-o.min())/(o.max()-o.min())
def sprites():
    n=700; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.hypot(x,y); g=np.clip(1-r,0,1)**2.2
    for nm,c in dict(beli=(255,250,240),topli=(255,196,110),ljub=(150,110,255),crveni=(220,20,30),plavi=(90,140,200),vatra=(255,120,40)).items(): save("sjaj-"+nm,c,g)
    save("senka",(0,0,0),np.clip(1-np.hypot(x,y),0,1)**1.4)
    m=np.clip(1-np.hypot(x,y)*1.02,0,1)
    save("prah",(255,240,210),cv2.resize(np.clip(1-r,0,1)**1.5,(96,96)))
    for nm,c in dict(magla=(205,214,222),dim=(28,24,24),zlato=(255,214,150)).items():
        h,w=700,1800; q=noise(h,w,3); yy=np.linspace(-1,1,h)[:,None]; xx=np.linspace(-1,1,w)[None]
        save(nm,c,np.clip(q*1.5-.45,0,1)*np.clip(1-yy**2,0,1)**1.5*np.clip(1-xx**4,0,1))
    h,w=1600,1100; yy,xx=np.mgrid[0:1:h*1j,0:1:w*1j]; a=np.zeros((h,w))
    for c,s,o in ((.18,.05,.9),(.34,.09,.7),(.55,.05,.55),(.70,.10,.6)): a+=o*np.exp(-((xx-(c+.35*(yy-.0)-.12))/(s*(.6+.9*yy)))**2)
    save("zrak",(255,244,220),a*np.clip(yy*5,0,1)*np.clip(1-yy,0,1)**1.1*.6*np.clip(np.minimum(xx,1-xx)*7,0,1))
    # scrims: dark at one edge, transparent at the other
    h=900; t=np.linspace(1,0,h)[:,None].repeat(1700,1); s=t*t*(3-2*t)
    for nm,c in dict(crna=(5,7,12),plum=(26,10,34),toplo=(30,14,6)).items(): save(f"zavesa-gore-{nm}",c,s*.93); save(f"zavesa-dole-{nm}",c,s[::-1]*.95)
    # rain: long thin streaks, tall seamless tile
    h,w=2400,1200; a=np.zeros((h,w),np.float32)
    for _ in range(330):
        px,py,l=rng.integers(0,w),rng.integers(0,h),int(rng.uniform(50,150)); o=float(rng.uniform(.15,.6)); th=int(rng.choice([1,1,2]))
        for d in (0,-h): cv2.line(a,(int(px),int(py+d)),(int(px-l*.10),int(py+l+d)),o,th,cv2.LINE_AA)
    save("kisa",(215,228,240),cv2.GaussianBlur(a,(0,0),.7))
    for k in range(3):
        s=120; yy,xx=np.mgrid[-1:1:s*1j,-1:1:s*1j]; ang=np.arctan2(yy,xx); f=.62+.07*np.sin(2*ang+k)+.05*np.sin(5*ang+2*k); save(f"pepeo{k}",(150,146,142) if k<2 else (255,150,60),np.clip((f-np.hypot(xx,yy*(1.2+.5*k)))*7,0,1))
    # postmark
    s=1000; im=Image.new("L",(s,s),0); d=ImageDraw.Draw(im); c=s//2
    d.ellipse((30,30,s-30,s-30),outline=255,width=26); d.ellipse((215,215,s-215,s-215),outline=255,width=16)
    f=FT(118); txt="BEOGRAD"
    for i,ch in enumerate(txt):
        an=-90+(i-3)*21; q=Image.new("L",(220,220),0); ImageDraw.Draw(q).text((110,110),ch,font=f,fill=255,anchor="mm"); q=q.rotate(-(an+90),resample=Image.BICUBIC); R=375
        im.paste(255,(int(c+R*np.cos(np.radians(an))-110),int(c+R*np.sin(np.radians(an))-110)),q)
    for i in (-1,0,1): an=90+i*16; d.regular_polygon((c+375*np.cos(np.radians(an)),c+375*np.sin(np.radians(an)),26),5,fill=255,rotation=0)
    d.text((c,c-88),"4. IV",font=FT(168),fill=255,anchor="mm"); d.text((c,c+92),"1941",font=FT(168),fill=255,anchor="mm"); d.line((250,c+4,s-250,c+4),fill=255,width=10)
    a=np.asarray(im)/255*np.clip(noise(s,s,9)*1.7+.12,.62,1); save("zig",(176,22,34),cv2.GaussianBlur(a,(0,0),1.1))
def patch():
    a=np.asarray(Image.open(E/'zig.png').convert('RGBA')).astype(np.float32)/255; s=a.shape[0]; yy,xx=np.mgrid[:s,:s]; d=np.clip((292-np.hypot(xx-s/2,yy-s/2))/14,0,1)*.9
    for n,c in (('zig-k',(233,217,184)),('zig-s',(214,212,207))):
        k=a[...,3:]; b=d[...,None]*(1-k); o=k+b; rgb=(a[...,:3]*k+np.array(c)/255*b)/np.maximum(o,1e-4); Image.fromarray((np.dstack([rgb,o])*255).astype(np.uint8)).save(E/f'{n}.png')
def grey():
    for n in ('magla','zrak','prah','kisa','golub0','golub1','golub2','golub3','golub4','golub5'):
        a=np.asarray(Image.open(E/f'{n}.png').convert('RGBA')).copy(); a[...,:3]=a[...,:3].astype(float).mean(2,keepdims=True).astype(np.uint8); Image.fromarray(a).save(E/f'{n}-s.png',compress_level=3)
def parts(src,pre,cnt,minarea):
    p=I/f"{src}.png"
    if not p.exists(): return
    im=np.asarray(Image.open(p).convert("RGBA")); k,lab,st,_=cv2.connectedComponentsWithStats((im[...,3]>60).astype(np.uint8))
    for i,j in enumerate(sorted(range(1,k),key=lambda q:-st[q][4])[:cnt]):
        x,y,w,h,ar=st[j]
        if ar<minarea: break
        c=im[y:y+h,x:x+w].copy(); c[...,3]=np.where(lab[y:y+h,x:x+w]==j,c[...,3],0); Image.fromarray(c).save(E/f"{pre}{i}.png")
    print(pre,i+1)
def bw(p):
    out=I/"cb"/p.name
    if out.exists(): return
    im=np.asarray(Image.open(p).convert("RGBA")); hsv=cv2.cvtColor(im[...,:3],cv2.COLOR_RGB2HSV).astype(np.float32); h,s=hsv[...,0]*2,hsv[...,1]/255
    sm=lambda v,a,b:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1)); lik=p.name[0] in "VRZP"
    red=sm(14-np.abs((h-3+180)%360-180),0,5)*sm(s,.52,.66)*(1 if lik else 0); vio=sm(34-np.abs(h-268),0,10)*sm(s,.12,.22)*(p.name[0]!="B")
    m=cv2.GaussianBlur(np.clip(red+vio,0,1),(0,0),1.4)[...,None]
    g=cv2.cvtColor(im[...,:3],cv2.COLOR_RGB2GRAY).astype(np.float32)/255; g=np.clip((g-.5)*(1.18 if p.name[0]!="B" else 1.1)+.5+(0 if p.name[0]!="B" else -.03),0,1); G=np.dstack([g*255]*3)*np.array([1.0,.992,.975])
    c=np.clip(im[...,:3]*np.array([1.05,1.0,1.08]),0,255); Image.fromarray(np.dstack([G*(1-m)+c*m,im[...,3]]).astype(np.uint8)).save(out,compress_level=3)
def card(p):
    """Background as an old postcard: 1.80 x 2.55 screen units, cream border, worn, slightly faded."""
    out=I/"r"/(p.stem+".png")
    if out.exists(): return
    im=Image.open(p).convert("RGB"); w,h=im.size; ch=int(w*2.47/1.72); top={"B17b":.05,"B16a":.12,"B22a":.02,"B23a":.13,"B23b":.10,"B18b":.10,"B19a":.10,"B19b":.12}.get(p.stem,.20); y0=min(h-ch,int(top*h)); im=im.crop((0,max(0,y0),w,max(0,y0)+ch))
    a=np.asarray(im).astype(np.float32); g=a.mean(2,keepdims=True); a=(g+(a-g)*.82)*np.array([1.03,1.0,.93])+np.array([10,7,2]); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    b=int(w*.045); W=Image.new("RGB",(w+2*b,ch+2*b),(246,238,220)); W.paste(im,(b,b)); a=np.asarray(W).astype(np.float32); a*=(1-.07*noise(*a.shape[:2],14))[...,None]
    m=Image.new("L",W.size,0); ImageDraw.Draw(m).rounded_rectangle((2,2,W.width-3,W.height-3),26,fill=255); Image.fromarray(np.dstack([np.clip(a,0,255),np.asarray(m)]).astype(np.uint8)).save(out,compress_level=3)
if __name__=="__main__":
    if not (E/"zig.png").exists() or "s" in sys.argv: sprites()
    parts("O-latice","latica",12,300); parts("O-pisma-lete","pismo",8,3000); parts("O-golubovi","golub",6,1500)
    for n in ("V18a","V14b","V07b"):      # mirrored poses
        if not (I/f"{n}-o.png").exists(): Image.open(I/f"{n}.png").transpose(Image.FLIP_LEFT_RIGHT).save(I/f"{n}-o.png",compress_level=3)
    grey(); patch()
    P=sorted(I.glob("*.png"))
    with ThreadPoolExecutor(6) as ex: list(ex.map(bw,P)); list(ex.map(card,[p for p in P if p.name[0]=="B"]))
    print("cb",len(list((I/"cb").iterdir())),"r",len(list((I/"r").iterdir())))
