"""Odobreni snimak v1 + dve recenice iz v5 ("cvece") + usporavanje. Preracunava titl i plan kadrova."""
import re, subprocess, wave, numpy as np
R=24000; TEMPO=.94
def rd(f):
    w=wave.open(f); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(R,1,2)
    return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
a,b=rd("naracija-v1.wav"),rd("sirovo/naracija-v5-sirovo.wav")
# (od, do) u v1; (od, do) u v5; pojacanje dB
CUT=[((20.05,23.40),(30.30,33.95),.7),((62.62,65.65),(78.55,81.45),-.8)]
f=int(.012*R); up=np.linspace(0,1,f)
def fade(x): x=x.copy(); x[:f]*=up; x[-f:]*=up[::-1]; return x
out=[];p=0
for (s,e),(u,v),g in CUT:
    out+=[fade(a[int(p*R):int(s*R)]),fade(b[int(u*R):int(v*R)]*10**(g/20))]; p=e
out.append(fade(a[int(p*R):])); y=np.concatenate(out)
w=wave.open("spojeno.tmp.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
w.writeframes(np.clip(y,-32767,32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg","-v","error","-y","-i","spojeno.tmp.wav","-af",f"atempo={TEMPO}","-ar",str(R),"-c:a","pcm_s16le","naracija.wav"],check=True)
def mapa(t):
    d=0
    for (s,e),(u,v),_ in CUT:
        if t>=e: d+=(v-u)-(e-s)
    return (t+d)/TEMPO
D=len(rd("naracija.wav"))/R
if __name__=="__main__":
    t=open("titl.py",encoding="utf-8").read()
    t=t.replace("donosio ljubičice","donosio cveće").replace("buketić ljubičica","buketić cveća")
    if "mapa" not in t:
        t=t.replace("D = 86.70\n","from spoji import mapa, D\n").replace("f = lambda","L = [(mapa(s), t) for s,t in L]  # vremena gore su iz snimka v1\nf = lambda",1)
    t=t.replace("if i and abs(snap-s) > .1: print(\"PROVERI\", s, snap, t)","if i and abs(snap-s) > .25: print(\"PROVERI\", s, snap, t)\n    if i and abs(snap-s) <= .25: s = snap").replace("n = L[i+1][0] if i+1 < len(L) else D","n = L[i+1][0] if i+1 < len(L) else D")
    t=t.replace("abs(b-n) < .1","abs(b-n) < .25")
    open("titl.py","w",encoding="utf-8").write(t)
    P="../scenario.md"; s=open(P,encoding="utf-8").read(); L=s.split("\n")
    I=[i for i,l in enumerate(L) if re.match(r"\| \d+ \| [\d.]+ \|",l)]
    assert len(I)==24 and "86,7 s" in s, "plan je vec preracunat"
    T=[mapa(float(L[i].split("|")[2])) for i in I]; T.append(np.ceil((D+1.8)*2)/2)
    for k,i in enumerate(I):
        c=L[i].split("|"); c[2]=f" {T[k]:.1f} "; c[3]=f" {round(T[k+1],1)-round(T[k],1):.1f} "
        c[4]=c[4].replace("... ljubičice","... cveće").replace("buketić ljubičica","buketić cveća"); c[5]=c[5].replace("LJUBIČICE","CVEĆE"); L[i]="|".join(c)
    s="\n".join(L).replace("86,7 s",f"{D:.1f} s".replace(".",",")).replace("88,5 s",f"{T[-1]:.1f} s".replace(".",",")).replace("1,8 s posle",f"{T[-1]-D:.1f} s posle".replace(".",","))
    open(P,"w",encoding="utf-8").write(s)
    d=np.diff(T); print("glas",round(D,2),"video",T[-1],"kadar min/max/prosek",d.min().round(1),d.max().round(1),d.mean().round(2))
