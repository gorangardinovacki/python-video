"""n1 + dve recenice iz n3 (isti glas) -> n1b.wav"""
import json,wave,numpy as np
from spojilib import rd,tis,rms
a,sr=rd("n1.wav"); b,_=rd("n3.wav"); w=lambda f:json.load(open(f,encoding="utf8")); A,B=w("n1.words.json"),w("n3.words.json"); n=lambda q:q["word"].lower().strip(".,?!")
def ods(x,W,p,k):
    S=tis(x,sr,.2); i=[i for i,q in enumerate(W) if n(q).startswith(p)][-1]; t0=W[i]["start"]; t1=W[i+k-1]["start"]
    l=min((s for s in S),key=lambda s:abs(s[1]-t0)); r=next(s for s in S if s[0]>t1+.12); return l[1]-.08,r[0]+.12
def zam(x,W,p,k):
    global b
    s,e=ods(x,W,p,k); u,v=ods(b,B,p,k); z=b[int(u*sr):int(v*sr)].copy(); o=x[int(s*sr):int(e*sr)]; z*=rms(o)/rms(z); m=int(.02*sr); z[:m]*=np.linspace(0,1,m); z[-m:]*=np.linspace(1,0,m); print(p,(round(s,2),round(e,2)),"<-",(round(u,2),round(v,2))); return s,e,z
i=[zam(a,A,"dve",3)]
j=[i2 for i2,q in enumerate(A) if n(q).startswith("ruž")]; nema=[q["start"] for q in A if n(q)=="nema"]
def zamN():
    S1,S3=tis(a,sr,.2),tis(b,sr,.2); f=lambda W,S:(lambda t:(min(S,key=lambda s:abs(s[1]-t))[1]-.08,next(s for s in S if s[0]>t+.6)[0]+.12))([q["start"] for q in W if n(q)=="nema"][1])
    s,e=f(A,S1); u,v=f(B,S3); z=b[int(u*sr):int(v*sr)].copy(); z*=rms(a[int(s*sr):int(e*sr)])/rms(z); print("nema",(s,e),"<-",(u,v)); return s,e,z
i.append(zamN()); y=a
for s,e,z in sorted(i,key=lambda q:-q[0]): y=np.r_[y[:int(s*sr)],z,y[int(e*sr):]]
o=wave.open("n1b.wav","wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes(np.clip(y,-32768,32767).astype(np.int16).tobytes())
