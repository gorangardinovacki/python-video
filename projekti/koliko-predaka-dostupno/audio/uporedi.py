"""Gde se muzika vraca posle tihog dela i koliko lici na odobrenu m2 iz Paradoksa (srednji spektar u oktavama, gustina udara)."""
import subprocess,numpy as np
def r(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
def op(x):
    n=2048; X=np.abs(np.fft.rfft(x[:len(x)//n*n].reshape(-1,n)*np.hanning(n),axis=1))**2; f=np.fft.rfftfreq(n,1/16000); e=[31,62,125,250,500,1000,2000,4000,8000]
    b=np.array([X[:,(f>=a)&(f<c)].sum() for a,c in zip(e,e[1:])]); h=np.sqrt((x[:len(x)//800*800].reshape(-1,800)**2).mean(1)); d=np.diff(np.log10(h+1e-4)); return 10*np.log10(b/b.sum()),(d>.12).sum()/(len(x)/16000)
o=op(r("../paradoks-lazljivca/audio/m2.wav")); print("odobrena",o[0].round(),round(o[1],2))
for m in ("m1","m2"):
    x=r(f"audio/{m}.wav"); s=op(x); print(m,s[0].round(),round(s[1],2),"razlika",round(np.abs(s[0]-o[0]).mean(),1))
    for a,b in ((44,50),(92,98)): h=np.sqrt((x[a*16000:b*16000].reshape(-1,3200)**2).mean(1)); print("  ",a," ".join(f"{20*np.log10(v+1e-6):.0f}" for v in h))
