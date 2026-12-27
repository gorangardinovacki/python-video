"""naracija.wav = stara naracija (v2 + tisina), sa recenicama "Nijedan nije znao... hteo da zivi." iz v3, jer je u v2 'hteo da zivi' nerazgovetno."""
import wave,numpy as np
def r(f): w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),"<i2").astype(np.float32),w.getframerate()
a,sr=r("../koliko-predaka/audio/naracija-tisina.wav"); b,_=r("../koliko-predaka/audio/v3.wav"); S=lambda t:int(t*sr); env=lambda x:np.sqrt(np.convolve(x**2,np.ones(480)/480,"same"))
def granice(x,p,q):   # pravi pocetak i kraj govora u [p,q]
    e=env(x[S(p):S(q)]); k=np.where(e>180)[0]; return p+k[0]/sr,p+k[-1]/sr
p,q=granice(b,95.3,100.1); seg=b[S(p-.12):S(q+.18)].copy(); o=a[S(88.0):S(92.5)]; g=np.sqrt((o[env(o)>300]**2).mean()/(seg[env(seg)>300]**2).mean()); seg*=g; n=S(.03); seg[:n]*=np.linspace(0,1,n); seg[-n:]*=np.linspace(1,0,n)
p2,_=granice(a,95.0,97.0); print("deo iz v3",round(p,2),round(q,2),"pojacanje",round(20*np.log10(g),1),"dB; 'A ti si tu' pocinje",round(p2,2))
y=np.concatenate([a[:S(87.75)],seg,np.zeros(S(2.35)),a[S(p2-.12):]]); w=wave.open("audio/naracija.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(y,-32767,32767).astype("<i2").tobytes()); print(round(len(y)/sr,2))
