"""Vreme svake reci iz naracije: transkript daje priblizno, pauze u snimku tacno. Izlaz: build/reci.json"""
import re, json, pathlib, difflib, subprocess
import numpy as np
H=pathlib.Path(__file__).resolve().parent; O=10.02
src=(H/"audio/titl.py").read_text(encoding="utf-8"); D=95.03; L=eval(re.search(r"^L=(\[.*?\])\n(?=def)",src,re.S|re.M).group(1))
ww=json.loads((H/"audio/naracija.words.json").read_text(encoding="utf-8"))
log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(H/"audio/naracija.wav"),"-af","silencedetect=noise=-40dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
sil=[(float(e)-float(d),float(e)) for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log)]
n=lambda s:re.sub(r"\W+","",s.lower()); out=[]
for a,b,t in L:
    a-=O; b-=O; tok=re.findall(r"\w+",t); w=[x for x in ww if a-.35<(x["start"]+x["end"])/2<b+.35]
    A="";T=[]
    for x in w:
        q=n(x["word"]); A+=q; T+=list(np.linspace(x["start"],x["end"],len(q),endpoint=False))
    B="".join(map(n,tok)); an=[(0,a)]
    for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        if m.size>1: an+=[(m.b+i,T[m.a+i]) for i in range(m.size)]
    an.append((len(B),b)); an=sorted(dict(an[::-1]).items()); X=[p for p,_ in an]; Y=np.maximum.accumulate(np.clip([y for _,y in an],a,b)); p=0
    for i,k in enumerate(tok):
        s=float(np.interp(p,X,Y)) if i else a
        near=[e for d,e in sil if abs(e-s)<.24 and e-d>.12]
        if i and near: s=min(near,key=lambda e:abs(e-s))
        if out and s<out[-1][1]+.06: s=out[-1][1]+.06
        out.append((k,round(s,3))); p+=len(n(k))
json.dump(out,open(H/"build/reci.json","w",encoding="utf-8"),ensure_ascii=False)
print(len(out)," ".join(f"{k}@{s:.2f}" for k,s in out))
