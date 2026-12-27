"""Sablon za price o licnostima: isecak, pecat, brojac sa ovalom, osvetljen citat, kucani natpis, pokret kamere.
Pokretanje: python sablon.py  ->  scenario.json"""
import json
from PIL import ImageFont, Image
F="assets/fonts/Roboto-Black.ttf"; M=400; PF=ImageFont.truetype(F,M)
CREAM,WHITE,INK,OKER,CRV="#FFF4E0","#FFFFFF","#1B1010","#E3A02E","#D3152C"; CAP=.711; DIA="ŠĐČĆŽ"
SH={"opacity":.55,"offset":.012,"softness":.025,"distance":.05}; SHB={"opacity":.6,"offset":.045,"softness":.07,"distance":.3}
END=21.4
wid=lambda t:PF.getlength(t)/M
asp=lambda f:(lambda s:s[0]/s[1])(Image.open(f).size)
class S:
    def __init__(s,id,a,b,cam,tr=None):
        s.id,s.a,s.b,s.n=id,a,b,0; s.L=[]; s.cam=cam; s.tr=tr
        s.img("podloga",(0,0),h=4.3,z=8,id="podloga",shadow=False)
    def t(s,x): return round(max(0,x-s.a),3)
    def add(s,ly,out=None):
        s.n+=1; ly={"id":f"l{s.n}","edge":False,"shadow":False,**ly}
        if out: ly["exit"]={"preset":"cut" if ly.pop("cutout",0) else "fade","at":s.t(out),"duration":.14}
        s.L.append(ly); return ly
    def img(s,f,pos,h,z=0,at=None,enter=None,out=None,**k):
        ly={"src":f"img/{f}.png","pos":list(pos),"screen_height":h,"z":z,"shadow":SHB,**k}
        if at is not None: ly["enter"]={"at":s.t(at),"duration":.5,**(enter or {"preset":"slide_from","dir":"down"})}
        return s.add(ly,out)
    def word(s,w,x,y,f,at,col=CREAM,out=None,enter="drop_in",dur=.24,z=-1,cutout=0,rot=0,shadow=SH,op=1):
        l,t,r,b=[q/M for q in PF.getbbox(w,anchor="ls")]
        return s.add({"text":{"content":w,"font":F,"color":col},"pos":[round(x+f*(l+r)/2,4),round(y-f*(t+b)/2,4)],"screen_height":round(f*(b-t+.12),4),"z":z,"rot_deg":rot,"opacity":op,"shadow":shadow,"enter":{"preset":enter,"at":s.t(at),"duration":dur},"cutout":cutout},out) if out else s.add({"text":{"content":w,"font":F,"color":col},"pos":[round(x+f*(l+r)/2,4),round(y-f*(t+b)/2,4)],"screen_height":round(f*(b-t+.12),4),"z":z,"rot_deg":rot,"opacity":op,"shadow":shadow,"enter":{"preset":enter,"at":s.t(at),"duration":dur}})
    def row(s,ws,y,f,maxw=1.72,**k):
        sp=.30; W=sum(wid(w) for w,_ in ws)+sp*(len(ws)-1); f=min(f,maxw/W); x=-W*f/2+k.pop("cx",0)
        for w,at in ws: s.word(w,x,y,f,at,**k); x+=(wid(w)+sp)*f
        return f,W*f
    def chip(s,ws,y,f,at,col=CRV,tc=WHITE,out=None,rot=0,maxw=1.5):
        """Traka sa recju: papir udari na sliku, kao pecat."""
        t=" ".join(w for w,_ in ws); f=min(f,maxw/wid(t)); hd=(CAP+(.2 if any(c in DIA for c in t) else 0))*f; p=.2*f
        s.add({"art":{"kind":"shape","shape":"rect","color":col,"seed":3,"texture":.25,"jitter":.25},"pos":[0,round(y+hd/2,4)],"screen_width":round(wid(t)*f+3.2*p,3),"screen_height":round(hd+2.4*p,3),"z":-.95,"rot_deg":rot,"shadow":SHB,"enter":{"preset":"drop_in","at":s.t(at),"duration":.22}},out)
        x=-wid(t)*f/2
        if rot: s.word(t,x,y,f,at,col=tc,out=out,rot=rot,shadow=False,dur=.22)
        else:
            for w,a in ws: s.word(w,x,y,f,a,col=tc,out=out,shadow=False); x+=(wid(w)+wid(" "))*f
    def typed(s,t,y,f,at,step=.045,col=CREAM,out=None,maxw=1.72):
        """Natpis se ispisuje slovo po slovo."""
        f=min(f,maxw/wid(t)); x0=-wid(t)*f/2
        for i,c in enumerate(t):
            if c!=" ": s.word(c,x0+wid(t[:i+1])*f-wid(c)*f,y,f,at+i*step,col=col,out=out,enter="cut",dur=0)
    def count(s,vals,y,f,at,dur,out=None,col=WHITE,suffix=""):
        """Brojac: usporava ka kraju, poslednji broj ostaje."""
        n=len(vals); T=[at+dur*(1-(1-i/(n-1))**.5) if n>1 else at for i in range(n)]
        for i,v in enumerate(vals):
            t=f"{v}{suffix}"; last=i==n-1
            a=(round(T[i]*30)-.5)/30; b=None if last else (round(T[i+1]*30)-.5)/30   # pola kadra ranije: nikad na granici
            if not last and b<=a: continue
            s.word(t,-wid(t)*f/2,y,f,a,col=col,out=b or out,enter="cut",dur=0,cutout=0 if last else 1,z=-1)
        return T[-1]
    def oval(s,pos,w,at,out=None,rot=-3):
        """Umesto crvenog kruga: mrlja boje iskoci iza broja."""
        s.img("oval",pos,h=round(w/2,3),z=-.5,at=at,enter={"preset":"pop","duration":.32},out=out,rot_deg=rot)
    def build(s):
        c={"dof":{"aperture":0},"keyframes":s.cam}; o={"id":s.id,"end":s.b,"camera":c,"layers":s.L}
        if s.tr: o["transition_in"]=s.tr
        return o
def cam(d,p0,p1,punch=None):
    k=[{"t":0,"pos":[*p0],"ease":"linear"},{"t":d,"pos":[*p1],"ease":"inOutSine"}]
    if punch: k+=[{"t":round(punch-.02,3),"zoom":1,"roll_deg":0,"ease":"linear"},{"t":round(punch+.08,3),"zoom":1.05,"roll_deg":.8,"ease":"outExpo"},{"t":round(punch+.6,3),"zoom":1,"roll_deg":0,"ease":"inOutSine"}]
    return sorted(k,key=lambda q:q["t"])
Z=[]; PH=2.45; PX=1.06-PH*asp("img/portret.png")/2; PY=-1.84+PH/2
push=lambda d="left":{"type":"push","duration":.4,"dir":d}

s=S("lice",0,1.85,cam(1.85,(0,0,-10),(0,0,-9.5),1.12)); Z.append(s)
s.img("portret",(PX,PY),PH,at=-.02,enter={"preset":"slide_from","dir":"down","duration":.6},id="portret")
s.row([("NJENIM",.05),("SLIKAMA",.36),("SU",.78),("SE",.96)],1.22,.17,maxw=1.6); s.chip([("RUGALI.",1.12)],.80,.36,1.12,rot=-3)

s=S("citat",1.85,5.05,cam(3.2,(0,0,-10),(0,.05,-9.5)),push("up")); Z.append(s); q=json.load(open("build/pasus.json"))
dh=2.75; dw=dh*q["dw"]/q["dh"]; dy=-.12; py=dy+(.5-q["cy"])*dh
s.img("dokument",(0,dy),dh,z=.5,id="dokument",rot_deg=0)
s.add({"color":"#0B0406","pos":[0,0],"screen_width":3.4,"screen_height":5,"z":.3,"opacity":.80,"enter":{"preset":"fade","at":s.t(2.92),"duration":.35}})
s.img("pasus",(0,py),round(q["h"]*dh,4),z=.2,id="pasus",at=2.92,enter={"preset":"fade","duration":.2},keyframes=[{"t":s.t(2.92),"scale":1,"ease":"linear"},{"t":s.t(3.4),"scale":1.03,"ease":"outBack"}])
s.chip([("NIŠTA",3.84),("DOBRO.",4.28)],-.80,.28,3.84,rot=-3)

s=S("rat",5.05,10.3,cam(5.25,(0,0,-10),(0,0,-9.4),8.82-5.05),push("left")); Z.append(s)
s.img("bozuri",(-.42,-.05),1.0,z=2.5,rot_deg=-7,at=5.1,enter={"preset":"slide_from","dir":"left"})
s.img("portret",(PX+.10,PY-.12),PH*.94,at=5.35,enter={"preset":"slide_from","dir":"right","duration":.6},id="portret")
s.oval((0,1.02),1.62,6.76); e=s.count(list(range(1900,1913)),.88,.44,5.5,1.25)
s.chip([("OTIŠLA",6.94),("U",7.62),("RAT.",7.72)],-1.16,.30,6.94,out=8.42); s.chip([("KAO",8.5),("BOLNIČARKA.",8.82)],-1.16,.26,8.5)

s=S("bolnica",10.3,16.1,cam(5.8,(0,0,-10),(0,.03,-9.3),15.02-10.3),push("up")); Z.append(s)
bh=1.62; s.img("bolnica",(0,.0),bh,z=0,at=10.3,enter={"preset":"swing","duration":.7},id="bolnica",rot_deg=-1.5)
s.img("bolnica-siva",(0,.0),bh,z=-.02,at=13.5,enter={"preset":"fade","duration":1.2},id="siva",rot_deg=-1.5,shadow=False)
s.typed("BOLNICA U VALJEVU",1.08,.19,10.62,.05,maxw=1.55)
s.row([("NASLIKALA",11.66),("JE",12.2)],-1.12,.17,out=13.4); s.chip([("1915.",12.38)],-1.50,.28,12.38,col=OKER,tc=INK,out=13.4)
s.row([("ISTE",13.46),("GODINE,",13.8)],-1.10,.17); s.row([("U",14.2),("NJOJ",14.5),("JE",14.76),("I",14.92)],-1.34,.17); s.chip([("UMRLA.",15.02)],-.18,.42,15.02,rot=-6)

s=S("danas",16.1,END,cam(END-16.1,(0,0,-10),(0,0,-9.3),18.62-16.1),push("left")); Z.append(s)
s.img("autoportret",(-.46,-.85),1.45,z=2,rot_deg=-6,at=16.5,enter={"preset":"slide_from","dir":"left","duration":.6})
s.img("portret",(PX+.12,PY-.26),PH*.84,at=16.2,enter={"preset":"slide_from","dir":"down","duration":.6},id="portret")
s.typed("NADEŽDA PETROVIĆ",1.20,.21,16.72,.055,maxw=1.58)
s.row([("NA",17.68),("NOVČANICI",17.88),("OD",18.4)],1.03,.14); s.oval((0,.70),1.24,18.58); s.count([0,20,40,60,80,100,120,140,155,170,180,190,195,200],.575,.36,18.0,.6)
s.chip([("DINARA",18.9)],.20,.20,18.9)

doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/nadezda-proba.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"}]},
 "style":{"grain":.035,"vignette":.24,"paper_edge":None,"background":"#2A0A10"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(sum(len(z.L) for z in Z),"slojeva")
