"""Duzina A i E u 'Kale'/'male'. python meri.py fajl.wav[:od:do] ..."""
import subprocess,sys,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=8);R=16000
def dec(f,a=0,b=999): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-to",str(b),"-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
for arg in sys.argv[1:]:
    f,*z=arg.split(":");o=float(z[0]) if z else 0;x=dec(f,o,float(z[1]) if z else 999)
    for s in m.transcribe(x,language="sr",word_timestamps=True)[0]:
        for w in s.words:
            t=w.word.strip().lower()
            if not any(q in t for q in("kal","male","кал")): continue
            if "kart" in t or "balkan" in t: continue
            i=max(0,int((w.start-.05)*R));y=x[i:int((w.end+.35)*R)];h=80;n=400
            F=np.lib.stride_tricks.sliding_window_view(y,n)[::h]*np.hanning(n);A=np.abs(np.fft.rfft(F,512));q=np.fft.rfftfreq(512,1/R)
            hi=20*np.log10(A[:,(q>550)&(q<2800)].sum(1)+1e-6);hi=np.convolve(hi,np.ones(5)/5,"same");pk=hi.max();on=hi>pk-17
            L=[];b=None
            for k,v in enumerate(np.r_[on,False]):
                if v and b is None:b=k
                if not v and b is not None:
                    if k-b>=6:L.append((b,k))
                    b=None
            print(f"{f:14} {w.word.strip():9} {o+w.start:6.2f}-{o+w.end:6.2f}  samoglasnicki delovi ms:",[int((b-a)*5) for a,b in L]," udubljenja:",[int(j*5) for j in range(6,len(hi)-6) if hi[j]==hi[j-6:j+7].min() and on[j-6:j+7].any() and hi[j]<pk-5])
