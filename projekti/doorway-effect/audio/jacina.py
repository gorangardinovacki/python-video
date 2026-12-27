"""Jacina glasa po recenicama: trazi tiha mesta i sapat. python jacina.py v1.wav ...
Sapat = tiho i bez osnovnog tona (mali udeo zvucnih okvira)."""
import subprocess,sys,numpy as np
for f in sys.argv[1:]:
    r=16000;a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar",str(r),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
    h=r//50;w=2*h;F=np.lib.stride_tricks.sliding_window_view(a,w)[::h];e=10*np.log10((F**2).mean(1)+1e-10)
    X=F-F.mean(1,keepdims=True);A=np.fft.irfft(np.abs(np.fft.rfft(X,2*w))**2)[:,:w];v=(A[:,r//400:r//70].max(1)/(A[:,0]+1e-9))>.45
    g=e>-42;S=[];s=None;t=0
    for i,x in enumerate(np.r_[g,np.zeros(20,bool)]):
        if x: s=i if s is None else s;t=i
        elif s is not None and i-t>=18:
            if t-s>20:S.append((s,t))
            s=None
    L=[(s/50,t/50,10*np.log10((10**(e[s:t][g[s:t]]/10)).mean()),v[s:t][g[s:t]].mean()) for s,t in S]
    m=np.median([x[2] for x in L]);print(f"== {f}: {len(L)} delova, sredina {m:.1f} dB, raspon {min(x[2] for x in L)-m:+.1f}..{max(x[2] for x in L)-m:+.1f}, zvucnost sredina {np.median([x[3] for x in L]):.2f}")
    for x in L:
        if x[2]<m-5 or x[3]<.4: print(f"   {x[0]:.1f}-{x[1]:.1f}s  {x[2]-m:+.1f} dB  zvucnost {x[3]:.2f}")
