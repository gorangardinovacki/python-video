"""Na svakih 0,2 s: da li su lica cela i nepokrivena, da li tekst prelazi preko lica i da li se vide odsecene ivice."""
import sys, json, math, collections, numpy as np
from kolaz import resolve, evaluate
from film import FACE, box
V=sys.argv[1]; tl=resolve(f"scenario-{V}.json"); d=json.load(open(f"scenario-{V}.json",encoding="utf-8")); X,Y=tl.width,tl.height
src={(s["id"],l["id"]):l for s in d["scenes"] for l in s["layers"]}; bad=collections.defaultdict(list); nm=lambda p:p.split("/")[-1][:-4]
R0={"V15a":.028,"V15b":.028,"P05b":.03,"P18a":.026,"P18b":.026,"P19a":.026,"V06a":.03,"Z23c":.03,"Z05a":.045,"P20b":.05}
for t in np.arange(0,tl.duration,.2):
    ps=evaluate(tl,t=float(t)).passes
    if len(ps)!=1: continue
    sid=getattr(ps[0],"scene",None) or getattr(ps[0],"scene_id",""); L=[(l,src.get((sid,l.id.split("/")[-1]),{})) for l in ps[0].layers]
    for i,(l,q) in enumerate(L):
        kt="text" in q or l.id.split("/")[-1].startswith("t") and "src" in q
        if kt and l.opacity>.9 and (l.cx-l.w/2<14 or l.cx+l.w/2>X-14 or l.cy-l.h/2<190): bad[("TEKST UZ IVICU",sid,str(q.get("text",{}).get("content") if "text" in q else "slovo"))].append((round(float(t),1),round(l.cx-l.w/2),round(l.cx+l.w/2),round(l.cy-l.h/2)))
        n=nm(q.get("src","")) if "src" in q else ""
        if n not in FACE or l.opacity<.6: continue
        a,x0,v0,x1,v1=box(n)
        if v1>.985 and l.cy+(v1-.5)*l.h<Y-1: bad[("DONJA IVICA",sid,n)].append((round(float(t),1),round(l.cy+(v1-.5)*l.h)))
        for k,(u,v) in enumerate(FACE[n]):
            r=R0.get(n,.10 if n[:3] in("V14","V18","P21") and n!="V18a" and n!="V18a-o" else .085)*l.h; cx,cy=l.cx+(u-.5)*l.w,l.cy+(v-.5)*l.h; F=(cx-r*.75,cy-r,cx+r*.75,cy+r)
            if F[0]<0 or F[2]>X or F[1]<0 or F[3]>Y: bad[("LICE VAN KADRA",sid,n,k)].append((round(float(t),1),[round(z) for z in F]))
            for m,p in L[i+1:]:
                if m.opacity<.5: continue
                e=nm(p["src"]) if "src" in p else ""
                if e[:5] in("latic","pepeo","prah","kisa","sjaj-","magla","dim","zavesa") or e.startswith(("sjaj","zavesa","zrak")) or "art" in p and p["art"].get("shape")=="ring" or "color" in p and "text" not in p: continue
                if e in FACE or e.startswith("O-") and (b:=box(e)): 
                    b=box(e); G=(m.cx+(b[1]-.5)*m.w,m.cy+(b[2]-.5)*m.h,m.cx+(b[3]-.5)*m.w,m.cy+(b[4]-.5)*m.h)
                else: G=(m.cx-m.w/2,m.cy-m.h/2,m.cx+m.w/2,m.cy+m.h/2)
                w=min(F[2],G[2])-max(F[0],G[0]); h=min(F[3],G[3])-max(F[1],G[1])
                if w>6 and h>6: bad[("LICE POKRIVENO",sid,n,k,e or str(p.get("text",{}).get("content","traka")))].append((round(float(t),1),round(w),round(h)))
print(V,"nalaza:",len(bad))
for k,v in bad.items(): print("  ",*k,"|",len(v),"x",v[0],"...",v[-1])
