"""v3 -> naracija-v3.wav: duge pauze skracene, 3 s tisine posle vrhunca. Govor se ne dira."""
import json,re,sys,wave,numpy as np
w=wave.open("v3.wav"); sr=w.getframerate(); assert w.getnchannels()==1; x=np.frombuffer(w.readframes(-1),np.int16)
W=json.load(open("v3.words.json",encoding="utf8")); h=int(.01*sr); e=np.array([np.sqrt((x[i:i+h].astype(float)**2).mean()) for i in range(0,len(x)-h,h)])/32768
t=e<10**(-42/20); S=[]; i=0
while i<len(t):
    if t[i]:
        j=i
        while j<len(t) and t[j]: j+=1
        if (j-i)*.01>=.3: S.append((i*.01,j*.01))
        i=j
    else: i+=1
kraj=[a["end"] for a in W if a["word"].lower().startswith(("smel","смел"))][0]
vrh=min(S,key=lambda s:abs(s[0]-kraj)); print("pauze",[(round(a,1),round(b-a,2)) for a,b in S]); print("vrhunac",kraj,vrh)
out=[]; p=0
for a,b in S:
    d=b-a; n=3.0 if (a,b)==vrh else d if d<=.75 else min(d,.75+(d-.75)*.35)
    if b>=len(t)*.01-.02: n=min(d,.6)
    m1=int((a+min(d,n)/2)*sr); m2=int((b-min(d,n)/2)*sr); out.append(x[p:m1])
    if n>d: out.append(np.zeros(int((n-d)*sr),np.int16))
    p=m2
    
out.append(x[p:]); y=np.concatenate(out)
o=wave.open("naracija-v3.wav","wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes()); print("bilo",len(x)/sr,"sada",round(len(y)/sr,2))
