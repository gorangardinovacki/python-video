import subprocess, numpy as np, glob, json
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def pitch(x):
    r=[]
    for i in range(0,len(x)-800,320):
        w=x[i:i+800]
        if np.sqrt((w**2).mean())<.03: continue
        w=w-w.mean(); a=np.correlate(w,w,"full")[799:]; k=60+int(a[53:229].argmax())-7
        if a[k]>.5*a[0]: r.append(16000/k)
    return np.median(r) if r else 0
def seg(x):
    e=np.array([np.sqrt((x[i:i+160]**2).mean()) for i in range(0,len(x)-160,160)])>.01
    out=[];s=None;last=0
    for i,v in enumerate(e):
        if v:
            if s is None:s=i
            last=i
        elif s is not None and i-last>35: out.append((s/100,(last+1)/100));s=None
    if s is not None: out.append((s/100,(last+1)/100))
    return out
def info(f,x,a,b):
    y=x[int(a*16000):int(b*16000)]; v=y[np.abs(y)>.01]
    t=" ".join(s.text for s in m.transcribe(y,language="sr",beam_size=5)[0])
    print(f"{f:26s} {a:6.2f}-{b:6.2f} dur {b-a:4.2f} rms {20*np.log10(np.sqrt((v**2).mean())):6.1f} f0 {pitch(y):4.0f} |{t}",flush=True)
x=load("naracija-v1.wav"); info("v1 ODOBRENO",x,20.15,23.35); info("v1 ODOBRENO",x,62.70,65.60)
for f in sorted(glob.glob("sirovo/naracija-v[2-9]-sirovo.wav")):
    x=load(f); n=len(x)/16000; print(f,round(n,1))
    for a,b in seg(x):
        if (.24*n<a<.36*n or .68*n<a<.84*n) and b-a>1.8: info(f,x,max(0,a-.05),b+.08)
