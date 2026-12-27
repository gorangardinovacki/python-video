"""Konacni zvuk: glas v4 (+1.4 s tisine) + muzika 1 + zvuci iz Kling klipova do pojave mede. -> miks.wav"""
import subprocess,sys,wave,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent)); from montaza import S,KRAJ
SR=48000; N=int(KRAJ*SR); t=np.arange(N)/SR
def rd(f,ch): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(f),"-vn","-ar",str(SR),"-ac",str(ch),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,ch).copy()
def fit(x): return np.r_[x,np.zeros((max(0,N-len(x)),x.shape[1]),np.float32)][:N]
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
v=rd(H/"v4.wav",1); c=int(36.6*SR); v=fit(np.r_[v[:c],np.zeros((int(1.4*SR),1),np.float32),v[c:]])[:,0]
h=int(.05*SR); gov=np.sqrt((v[:N//h*h].reshape(-1,h)**2).mean(1))>10**(-42/20); G=np.repeat(gov,h); G=np.r_[G,np.zeros(N-len(G),bool)]; v*=10**((-19-db(v[G]))/20)
m=fit(rd(H/"m1.wav",2)[int(.55*SR):]); m*=10**(np.interp(t,[0,2,4.4,5.5,71],[12,11,9,0,0])/20)[:,None]
g=np.convolve(np.pad(gov.astype(float),(8,8),"edge"),np.hanning(17)/np.hanning(17).sum(),"same")[8:-8]; m*=10**(np.interp(t,(np.arange(len(g))+.5)*.05,np.clip(g*1.6,0,1))*-8/20)[:,None]; m*=10**((-19-17-db(m[G]))/20)
m*=10**(np.interp(t,[11.5,12.5,17,18,29,30.5,34,35,53,54.5,60.5,62],[0,-3,-3,0,0,-2,-2,0,0,-4.5,-4.5,-1])/20)[:,None]
fx=np.zeros((N,2),np.float32); NIVO={"k01":-38,"k02-b":-33,"k03":-37,"k04":-33,"k05":-40,"k07":-32}
for i,(s,kl,od,br,*_) in enumerate(S):
    if s>=33.9 or kl not in NIVO: continue
    e=S[i+1][0]; a=rd(H.parent/"klipovi"/(kl+".mp4"),2); a*=10**((NIVO[kl]-db(a))/20); a=a[int(od*SR):int(od*SR)+int((e-s)*SR)]; p=int(.05*SR); r=np.linspace(0,1,p)[:,None]; a[:p]*=r; a[-p:]*=r[::-1]; k=int(s*SR); fx[k:k+len(a)]+=a
fx=np.clip(fx,-.12,.12)
print("glas-muzika dB po 6 s:",[round(float(db(v[a:a+6*SR][G[a:a+6*SR]])-db(m[a:a+6*SR][G[a:a+6*SR]])),1) for a in range(0,int(63*SR),6*SR)])
x=v[:,None]+m+fx; x[-int(1.3*SR):]*=np.linspace(1,0,int(1.3*SR))[:,None]
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","volume=3.5dB,alimiter=limit=0.8:level=0:attack=3:release=80","-c:a","pcm_s16le",str(H/"miks.wav")],input=x.astype(np.float32).tobytes())
