"""m2.wav: odseci tihi pocetak, a 4 s koje fale dopuni u tihom delu oko 28. sekunde. Tisina posle vrhunca ostaje na mestu."""
import wave,numpy as np
w=wave.open("audio/m2.wav"); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
e=np.abs(x).max(1); s=np.argmax(e>.01); D=s; print("tisina na pocetku",s/sr)
c=int(29.6*sr); n=int(1.8*sr); u=np.linspace(0,np.pi/2,n)[:,None]
a=x[D:D+c+n]; y=np.r_[a[:c],a[c:c+n]*np.cos(u)+x[c:c+n]*np.sin(u),x[c+n:]]
t=np.arange(len(y))/sr; g=np.interp(t,[0,.8,65.8,66.8,69.2,70.6,200],[0,1,1,.35,.35,1,1])[:,None]; y=y*g
W=wave.open("audio/muzika.wav","wb"); W.setnchannels(2); W.setsampwidth(2); W.setframerate(sr); W.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
print(len(y)/sr,[round(20*np.log10(np.sqrt((y[k*sr:(k+1)*sr]**2).mean())+1e-6)) for k in range(len(y)//sr)])
