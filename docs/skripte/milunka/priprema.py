"""Cele fotografije, papir za pismo, popunjena maska, glas sa tisinom i muzika."""
import cv2,numpy as np,wave,subprocess
from PIL import Image,ImageFilter
def foto(k,box,n,s):
    i=Image.open(f"izvor/{k}.jpg").convert("L"); W,H=i.size; i=i.crop([int(b*q) for b,q in zip(box,(W,H,W,H))]); g=np.asarray(i).astype(float); a,b=np.percentile(g,(1,99)); g=np.clip((g-a)/(b*1.06-a),0,1)**1.12*228+8
    i=Image.fromarray(np.dstack([g,g*.985,g*.955]).astype(np.uint8)); i=i.resize((int(i.width*s/i.height),s),3); i.convert("RGBA").save(f"img/{n}.png",compress_level=3); print(n,i.size)
foto("tri",(0,0,1,1),"f-tri",2400); foto("u1917",(.02,.01,.98,.97),"f-u1917",2400); foto("bizerta",(.12,.04,.97,.93),"f-bizerta",1700); foto("solun",(.03,.04,.97,.96),"f-solun",1200); foto("kosa",(.04,.0,.96,.58),"f-kosa",2000)
a=np.array(Image.open("img/puska.png")); m=cv2.morphologyEx((a[...,3]>120).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61))); h=a.shape[0]; z=np.zeros_like(m); w=a.shape[1]; z[int(h*.45):int(h*.80),int(w*.56):int(w*.80)]=1; m*=z; a[...,3]=np.maximum(a[...,3],cv2.GaussianBlur(cv2.erode(m,np.ones((5,5)))*255.,(0,0),1.5).astype(np.uint8)); Image.fromarray(a).save("img/puska.png")
r=np.random.default_rng(2); n=cv2.GaussianBlur(r.normal(0,1,(1000,1400)),(0,0),1)*9+cv2.GaussianBlur(r.normal(0,1,(1000,1400)),(0,0),60)*350; p=np.clip(np.array([226,208,172.])+n[...,None],0,255); 
for y in range(150,960,95): p[y:y+2,90:1310]*=.82
Image.fromarray(p.astype(np.uint8)).convert("RGBA").save("img/papir.png")
for k in ("m1","m2","m3","m4","kapa","lutka","makaze"):
    i=Image.open(f"img/{k}.png").convert("RGBA"); i.crop(i.getchannel("A").point(lambda v:255*(v>30)).getbbox()).save(f"img/{k}.png")
w=wave.open("audio/v2.wav"); sr=w.getframerate(); v=np.frombuffer(w.readframes(w.getnframes()),np.int16); c=int(89.05*sr); o=np.concatenate([v[:c],np.zeros(int(2.2*sr),np.int16),v[c:],np.zeros(int(3*sr),np.int16)])[:int(109.5*sr)]
f=wave.open("audio/naracija.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(o.tobytes())
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/m2.wav","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy(); S=48000
k=next(k for k in range(0,len(m),480) if np.abs(m[k:k+480]).max()>.02); m=m[max(0,k-1200):]; e=lambda t:np.sqrt((m[int(t*S):int((t+.4)*S)]**2).mean()); q=min(np.arange(84,92,.2),key=e); c=int((q+.2)*S); L=9600; d=np.linspace(1,0,L)[:,None]; m[c-L:c]*=d; m[c:c+L]*=d[::-1]
m=np.concatenate([m[:c],np.zeros((int(1.9*S),2),np.float32),m[c:],np.zeros((3*S,2),np.float32)])[:int(109.5*S)]; m[-S:]*=np.linspace(1,0,S)[:,None]
f=wave.open("audio/muzika.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(m,-1,1)*32767).astype(np.int16).tobytes()); print("pocetak",k/S,"tisina na",q,[int(20*np.log10(np.sqrt((m[j:j+2*S]**2).mean())+1e-6)) for j in range(0,len(m),2*S)])
