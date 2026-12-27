"""Isecci sa 'Kale' i 'Rumunija' iz vise snimaka u jedan fajl. python uporedi.py v3 v4 ... -> uporedi.wav"""
import subprocess,sys,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=8);R=24000;O=[];T=0
def dec(f,r,a,b): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-to",str(b),"-i",f,"-ar",str(r),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
for v in sys.argv[1:]:
    W=[]
    for a,b in ((6,32),(48,68)):
        W+=[(x.word.strip().lower(),a+x.start,a+x.end) for s in m.transcribe(dec(v+".wav",16000,a,b),language="sr",word_timestamps=True)[0] for x in s.words]
    D=[]
    for i,(w,s,e) in enumerate(W):
        if w.startswith(("kal","rumunij")) or (w.startswith("ada") and "kal" in w): D.append((w,W[max(0,i-1)][1] if w.startswith("kal") else s,e))
    print(v,f"pocinje {T:.1f}s",[(w,round(s,1),round(e,1)) for w,s,e in D])
    for w,s,e in D:
        x=dec(v+".wav",R,max(0,s-.25),e+.45).copy();n=R//50;x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);x*=.1/np.sqrt((x**2).mean());x=np.clip(x,-.98,.98)
        O+=[x,np.zeros(R//2)];T+=len(x)/R+.5
    O.append(np.zeros(R*3//2));T+=1.5
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(R),"-ac","1","-i","-","uporedi.wav"],input=np.concatenate(O).astype(np.float32).tobytes())
