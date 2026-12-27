"""Menja pasus 'Zvalo se Ada Kale ... prosto zaboravile.' u v6 novim snimkom. python ugradi.py -> v7.wav (a), v8.wav (c), uporedi.wav"""
import subprocess,wave,numpy as np
from faster_whisper import WhisperModel
R=24000
def dec(f,r=R): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar",str(r),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
def pise(f,x):
    w=wave.open(f,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(x,-.99,.99)*32767).astype("<i2").tobytes());w.close()
def delovi(x,prag=-45,pauza=.3):
    h=R//100;e=np.array([10*np.log10((x[i:i+h]**2).mean()+1e-10) for i in range(0,len(x)-h,h)]);on=np.flatnonzero(e>prag);S=[[on[0],on[0]]]
    for i in on[1:]:
        if i-S[-1][1]>pauza*100:S.append([i,i])
        S[-1][1]=i
    return [(a/100,(b+1)/100) for a,b in S]
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean())
v=dec("v6.wav");D=delovi(v)
W=[(w.word.strip().lower(),w.start,w.end) for s in WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=8).transcribe(dec("v6.wav",16000)[:16000*40],language="sr",word_timestamps=True)[0] for w in s.words]
z=next(s for w,s,e in W if w.startswith("zval"));k=next(e for w,s,e in W if w.startswith("zaborav"))
i=min(range(len(D)),key=lambda n:abs(D[n][0]-z));j=min(range(len(D)),key=lambda n:abs(D[n][1]-k))
A,B=D[i][0],D[j][1];print("v6 pasus",A,B,"whisper",round(z,2),round(k,2),"pauze oko:",round(A-D[i-1][1],2),round(D[j+1][0]-B,2))
s0,s1=int((A-.08)*R),int((B+.12)*R);old=v[s0:s1];n=int(.02*R)
def spoj(x):
    x=x.copy();x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);l=v[:s0].copy();l[-n:]*=np.linspace(1,0,n);r=v[s1:].copy();r[:n]*=np.linspace(0,1,n);return np.concatenate([l,x,r])
P=[]
for k,o in (("a","v7.wav"),("c","v8.wav")):
    x=dec(f"kale/{k}.wav");d=delovi(x);x=x[max(0,int((d[0][0]-.08)*R)):int((d[-1][1]+.12)*R)];g=rms(old)/rms(x);x*=g;pise(o,spoj(x));print(o,"pojacanje",round(20*np.log10(g),1),"dB, vrh",round(np.abs(x).max(),2),"trajanje pasusa",round(len(x)/R,1),"staro",round(len(old)/R,1),"ukupno",round((len(v)-len(old)+len(x))/R,1));P.append(x)
u=dec("kale/uzor.wav");u*=rms(old)/rms(u);t=np.zeros(R);pise("uporedi.wav",np.concatenate([u,t,old,t,P[0],t,P[1]]));q=0
for nm,x in (("uzor",u),("v6",old),("v7",P[0]),("v8",P[1])): print(nm,"pocinje",round(q,1));q+=len(x)/R+1
