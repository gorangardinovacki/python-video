"""Sablon za price o licnostima: isecak, pecat, brojac sa ovalom, osvetljen citat, kucani natpis, pokret kamere.
Biblioteka: uvozi je film.py"""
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
