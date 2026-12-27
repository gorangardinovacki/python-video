"""Bolnicarka, novcanica koja se okrece (nas crtez, ne kopija prave novcanice), glas i muzika za ceo film."""
import cv2,numpy as np,wave,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
F=lambda s:ImageFont.truetype("assets/fonts/Roboto-Black.ttf",s)
# fotografija: samo crno-belo i kontrast; zelenkasto-ljubicasti sum skenera se gubi u sivom
g=cv2.imread("izvor/bolnicarka.jpg").astype(np.float32); g=g[8:-8,6:-6]; g=cv2.GaussianBlur(g.min(2)*.35+g.mean(2)*.65,(0,0),1.1)
lo,hi=np.percentile(g,(2,97)); g=np.clip((g-lo)/(hi-lo),0,1)**.95*225+14
g=np.where(g>205,205+(g-205)*.35,g); B=Image.fromarray(g.astype(np.uint8)).resize((1324,1868),3).filter(ImageFilter.UnsharpMask(2.2,60,2))
B=Image.merge("RGB",[B.point(lambda v,k=k:int(v*k)) for k in(1,.975,.93)]); B.convert("RGBA").save("img/bolnicarka.png",compress_level=3)
por=Image.open("img/portret.png").convert("RGBA"); aut=Image.open("izvor/autoportret.jpg").convert("RGB")
def frames(front,back,name,N=12):
    W,H=front.size
    for i in range(N+1):
        c=np.cos(np.pi*i/N); im=(front if c>0 else back); w=max(6,int(W*abs(c))); k=.45+.55*abs(c)
        q=np.asarray(im.resize((w,H),2)).astype(float); q[...,:3]*=k; o=Image.new("RGBA",(W,H)); o.paste(Image.fromarray(q.astype(np.uint8)),((W-w)//2,0)); o.save(f"img/{name}{i}.png",compress_level=3)
# visoka karta: slikarka / bolnicarka
W,H=1100,1500; A=ImageOps.fit(ImageOps.crop(Image.open("izvor/resnik.jpg").convert("RGB"),150),(W,H),3,centering=(.35,.5)); A=Image.blend(A,Image.new("RGB",(W,H),"#20080A"),.12); h=1240; q=por.resize((int(h*por.width/por.height),h),3); A.paste(q,(W-int(q.width*.90),H-h+40),q)
frames(A.convert("RGBA"),ImageOps.fit(B,(W,H),3,centering=(.5,.12)).convert("RGBA"),"karta")
# polozena novcanica
def note(ph,left):
    W,H=1470,700; y,x=np.mgrid[0:H,0:W]; r=np.random.default_rng(4); b=np.array([232,176,84.]); im=np.ones((H,W,3))*b
    for k in range(9): im-=(np.abs(np.sin(x/ (70+k*9)+np.sin(y/(60+k*7)+k)*1.7+k))<.03)[...,None]*np.array([26,34,30.])
    im+=r.normal(0,3,(H,W,1)); I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert("RGBA"); d=ImageDraw.Draw(I); d.rectangle((26,26,W-27,H-27),outline="#7A2A18",width=7)
    X=70 if left else W-70; d.text((X,60),"200",font=F(250),fill="#6E1420",anchor="lt" if left else "rt"); d.text((X,H-70),"DINARA",font=F(104),fill="#6E1420",anchor="lb" if left else "rb"); 
    if ph.mode=="RGBA": h=int(H*1.35); p=ph.resize((int(h*ph.width/ph.height),h),3).crop((0,0,int(h*ph.width/ph.height),H-90)); I.paste(p,(W-p.width-34,57),p)
    else: p=ImageOps.fit(ph,(520,H-66),3,centering=(.5,.1)); I.paste(p,((W-p.width-33) if left else 33,33))
    return I
frames(note(por,True),note(B,False),"nov")
i=Image.open("izvor/resnik.jpg").convert("RGB"); w,h=i.size; i=i.crop((int(w*.02),int(h*.02),int(w*.98),int(h*.98))); s=2300/i.height; i.resize((int(i.width*s),2300),3).convert("RGBA").save("img/resnik-v.png",compress_level=3)
# glas: v2 do "Poslednji put", tisina, pa novi kraj (k3)
def rd(f): w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768,w.getframerate()
a,sr=rd("audio/v2.wav"); b,s2=rd("audio/k3.wav"); assert sr==s2
R=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean()); a=a[:int(67.25*sr)]; print("odnos glasnoce",R(a)/R(b)); b=b*R(a)/R(b)
o=np.zeros(int(111*sr)); o[:len(a)]=a; i=int(69*sr); o[i:i+len(b)]=b
o*=.9/np.abs(o).max(); w=wave.open("audio/naracija.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype(np.int16).tobytes())
# muzika m2: bez tihog pocetka, mek ulaz i kraj
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/m2.wav","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
n=next(k for k in range(0,len(m),480) if np.abs(m[k:k+480]).max()>.02); n=max(0,n-2400); print("pocetak muzike",n/48000); m=m[n:]; c=int(69*48000); f=np.linspace(1,0,9600)[:,None]; m[c-9600:c]*=f; m[c:c+9600]*=f[::-1]; m=np.concatenate([m[:c],np.zeros((int(2.67*48000),2),m.dtype),m[c:]])[:111*48000]
e=int(2.0*48000); m[-e:]*=np.linspace(1,0,e)[:,None]**1.5
w=wave.open("audio/muzika.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(m,-1,1)*32767).astype(np.int16).tobytes()); print("muzika",len(m)/48000)
print([int(20*np.log10(np.sqrt((m[k:k+96000]**2).mean())+1e-6)) for k in range(0,len(m),96000)])
