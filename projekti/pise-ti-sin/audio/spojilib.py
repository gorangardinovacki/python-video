"""Citanje i trazenje tisine."""
import wave,numpy as np
def rd(f):
    w=wave.open(f); assert w.getnchannels()==1; return np.frombuffer(w.readframes(-1),np.int16).astype(float),w.getframerate()
def tis(x,sr,d=.25,db=-42):
    h=int(.01*sr); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)])/32768<10**(db/20); S=[];i=0
    while i<len(e):
        if e[i]:
            j=i
            while j<len(e) and e[j]: j+=1
            if (j-i)*.01>=d: S.append((i*.01,j*.01))
            i=j
        else: i+=1
    return S
rms=lambda x:np.sqrt((x[np.abs(x)>300]**2).mean())
