"""naracija-film.wav: tisina 1.8 s posle 'nosis previse'. muzika.wav: m2 od 3.0 s, sa dva neprimetna spoja u taktu: povratak muzike pada na 'Posalji', zavrsni ton na kraj filma."""
import wave,subprocess,numpy as np
PAUZA=1.8; END=95.2; SR=48000
w=wave.open("audio/naracija.wav"); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),"<i2"); c=int(83.5*sr)
o=wave.open("audio/naracija-film.wav","wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.concatenate([a[:c],np.zeros(int(PAUZA*sr),"<i2"),a[c:]]).tobytes()); o.close()
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/m2.wav","-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
m=x.mean(1); e=lambda t0,t1:20*np.log10(np.sqrt((m[int(t0*SR):int(t1*SR)].reshape(-1,SR//20)**2).mean(1))+1e-6)
poc=next(t for t in np.arange(0,8,.05) if np.abs(m[int(t*SR):int((t+.05)*SR)]).max()>.02); q=e(84,88); pov=84+.05*next(i for i in range(20,80) if q[i]>-18); q=e(94,100); print("pocetak",round(poc,2),"povratak",round(pov,2)); print("kraj",[round(v) for v in q[::4]])
hop=480; n=2048; F=np.log1p(30*np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m,n)[::hop]*np.hanning(n),axis=1))[:,2:300]).astype(np.float32); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-6
def spoj(lo,hi,l0,l1):
    """najbolje mesto t i skok l (s): t -> t+l zvuci kao nastavak"""
    best=(-1,0,0)
    for l in range(int(l0*100),int(l1*100)+1):
        s=(F[int(lo*100):int(hi*100)]*F[int(lo*100)+l:int(hi*100)+l]).sum(1); s=np.convolve(s,np.ones(80)/80,"same")[40:-40]; k=int(s.argmax())
        if s[k]>best[0]: best=(float(s[k]),lo+(k+40)/100,l/100)
    return best
cilj=85.62            # 'Posalji' u filmu
zel=cilj-(pov-poc)    # toliko prvi deo mora da se produzi
s1=spoj(20,78,-zel-.12,-zel+.12); g1=-s1[2]; print("spoj1",s1,"treba",round(zel,2))
kr=next(t for t in np.arange(99.5,95,-.05) if np.abs(m[int(t*SR):int((t+.05)*SR)]).max()>.12); visak=kr-poc+g1-(END-.75); s2=spoj(86.5,94.5,visak-.35,visak+.35); print("poslednji ton",round(kr,2),"spoj2",s2,"treba",round(visak,2))
D=[(poc,s1[1]),(s1[1]-g1,s2[1]),(s2[1]+s2[2],len(m)/SR)]; k=int(.06*SR); u=np.linspace(0,np.pi/2,2*k)[:,None]; y=x[int(D[0][0]*SR):int(D[0][1]*SR)+k].copy()
for p,r in D[1:]: b=x[int(p*SR)-k:int(r*SR)+k].copy(); y[-2*k:]=y[-2*k:]*np.cos(u)+b[:2*k]*np.sin(u); y=np.concatenate([y,b[2*k:]])
y=y[:int(END*SR)]; y=np.pad(y,((0,int(END*SR)-len(y)),(0,0))); f=int(.35*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
o=wave.open("audio/muzika.wav","wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); o.close(); print("povratak u filmu",round(pov-poc+g1,2))
