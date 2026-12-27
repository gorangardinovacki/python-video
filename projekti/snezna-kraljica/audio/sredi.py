"""Muzika: odseci tisinu, pojacaj tihi pocetak, utisaj pod glasom. Pravi muzika.wav (cista) i proba-*.mp3"""
import subprocess,sys,wave,numpy as np
SR=48000
def rd(f,ch): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar",str(SR),"-ac",str(ch),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,ch).copy()
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
D=70.5; N=int(D*SR); v=rd("naracija.wav",1)[:,0]; v=np.r_[v,np.zeros(max(0,N-len(v)),np.float32)][:N]
h=int(.05*SR); e=np.sqrt((v[:N//h*h].reshape(-1,h)**2).mean(1)); gov=e>10**(-42/20); v*=10**((-19-db(v[np.repeat(gov,h)]))/20)
def radi(f,off,env,out):
    m=rd(f,2)[int(off*SR):]; m=np.r_[m,np.zeros((max(0,N-len(m)),2),np.float32)][:N]; t=np.arange(N)/SR
    m*=10**(np.interp(t,*zip(*env))/20)[:,None]
    if out=="1":
        W=wave.open("muzika.wav","wb"); W.setnchannels(2); W.setsampwidth(2); W.setframerate(SR); W.writeframes((np.clip(m,-1,1)*32767).astype(np.int16).tobytes())
    # glas prisutan -> -8 dB, meko
    g=np.convolve(np.pad(gov.astype(float),(8,8),"edge"),np.hanning(17)/np.hanning(17).sum(),"same")[8:-8]; g=np.clip(g*1.6,0,1)
    duck=10**(np.interp(t,(np.arange(len(g))+.5)*.05,g)*-8/20)
    m=m*duck[:,None]; mask=np.repeat(gov,h); k=10**((-19-17-db(m[:len(mask)][mask]))/20); m*=k
    raz=[round(float(db(v[a*SR:b*SR][np.repeat(gov,h)[a*SR:b*SR]])-db(m[a*SR:b*SR][np.repeat(gov,h)[a*SR:b*SR]])),1) for a,b in((0,10),(10,18),(18,27),(27,36),(43,49),(49,61),(61,66))]
    x=m+v[:,None]; x*=10**(5/20); x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","alimiter=limit=0.84:level=0:attack=3:release=80","-b:a","192k",f"proba-muzika-{out}.mp3"],input=x.astype(np.float32).tobytes()); print(out,"glas iznad muzike po delovima (dB):",raz)
radi("m1.wav",.55,[(0,12),(2,11),(4.4,9),(5.5,0),(71,0)],"1")
radi("m2.wav",5.1,[(0,0),(71,0)],"2")
