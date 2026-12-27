"""m1.wav: 1.9 s dodato u tihom delu oko 29. sekunde, tisina tacno posle Ruzine recenice (103.9 do 106.5)."""
import wave,numpy as np
w=wave.open("audio/m1.wav"); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768; x=x[int(.45*sr):]
c=int(30.2*sr); d=int(1.9*sr); n=int(1.4*sr); u=np.linspace(0,np.pi/2,n)[:,None]; y=np.r_[x[:c],x[c:c+n]*np.cos(u)+x[c-d:c-d+n]*np.sin(u),x[c-d+n:]]
t=np.arange(len(y))/sr; y*=np.interp(t,[0,.3,103.6,104.3,106.2,107,200],[0,1,1,.5,.5,1,1])[:,None]
W=wave.open("audio/muzika.wav","wb"); W.setnchannels(2); W.setsampwidth(2); W.setframerate(sr); W.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); print(len(y)/sr,[round(20*np.log10(np.sqrt((y[k*sr:(k+1)*sr]**2).mean())+1e-6)) for k in range(98,len(y)//sr)])
