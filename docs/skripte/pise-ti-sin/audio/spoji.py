"""Narator + Ruzine dve recenice. python spoji.py n3.wav r-GLAS.wav IZLAZ.wav [najduza_pauza]  Govor se ne dira, samo pauze."""
import json,sys,wave,numpy as np
from spojilib import rd,tis,rms
x,sr=rd(sys.argv[1]); r,s2=rd(sys.argv[2]); assert sr==s2; M=float(sys.argv[4]) if len(sys.argv)>4 else .9
W=json.load(open(sys.argv[1][:-4]+".words.json",encoding="utf8")); n=lambda q:q["word"].lower().strip(".,?")
I=[i for i,a in enumerate(W) if n(a).startswith("don")][-1]; J=[i for i,a in enumerate(W) if n(a)=="dugo"][-1]; t2,t3=W[I-1]["start"],W[J-1]["start"]
R=tis(r,sr); g=max((q for q in R if .3<q[0] and q[1]<len(r)/sr-1),key=lambda q:q[1]-q[0]); k=lambda a:a*rms(x)/rms(r)*.95
def obrub(a):
    q=np.where(np.abs(a)>260)[0]; a=a[max(0,q[0]-int(.06*sr)):q[-1]+int(.15*sr)].copy(); m=int(.02*sr); a[:m]*=np.linspace(0,1,m); a[-m:]*=np.linspace(1,0,m); return a
c=int((g[0]+g[1])/2*sr); z1,z2=k(obrub(r[:c])),k(obrub(r[c:])); S=tis(x,sr); f=lambda t:next(q for q in S if q[0]>t+.12 and q[1]-q[0]>.4); u2,u3=f(t2),f(t3); print("rupe",u2,t2,u3,t3)
Z=lambda d:np.zeros(int(d*sr)); out=[];p=0
for a,b in S:
    d=b-a; e=min(d,.9*M+(d-.9*M)*.35) if d>.9*M else d
    if (a,b) in(u2,u3): out+=[x[p:int((a+.1)*sr)],*( [Z(.75),z1,Z(.9)] if (a,b)==u2 else [Z(1.0),z2,Z(3.0)])]; p=int((b-.08)*sr)
    elif a>.05 and b<len(x)/sr-.05: out.append(x[p:int((a+e/2)*sr)]); p=int((b-e/2)*sr)
out.append(x[p:]); y=np.concatenate(out); o=wave.open(sys.argv[3],"wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes(np.clip(y,-32768,32767).astype(np.int16).tobytes()); print(sys.argv[3],len(x)/sr,"->",round(len(y)/sr,2))
