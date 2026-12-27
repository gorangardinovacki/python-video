"""Delovi za film: vreme reci iz naracije, zlatni natpisi, scena sa slikom, sjajem, pahuljama. Uvozi ga film.py"""
import json,re,wave,math,hashlib,difflib,os,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
F="assets/fonts/Roboto-Black.ttf"; M=400; PF=ImageFont.truetype(F,M); CAP=.711; D=10.; HY=16/9; END=125.0
CREAM,CRV="#FFF1DA","#8E1B22"; SH={"opacity":.8,"offset":.012,"softness":.03,"distance":.05}
rnd=random.Random(7); FX=[]; Z=[]
wid=lambda t:PF.getlength(t)/M
# --- vreme svake reci iz naracije
nn=lambda s:re.sub(r"\W+","",s.lower())
W=json.load(open("audio/naracija.words.json",encoding="utf8")); W=W if isinstance(W,list) else W["words"]
TX=open("naracija.txt",encoding="utf8").read().split(); T=[0.]*len(TX)
for op,a,b,c,d in difflib.SequenceMatcher(None,[nn(x) for x in TX],[nn(x["word"]) for x in W],autojunk=False).get_opcodes():
    for i in range(a,b):
        if b-a==d-c: T[i]=W[c+i-a]["start"]
        else: s,e=W[c]["start"],W[d-1]["end"]; L=[len(x)+1 for x in TX[a:b]]; T[i]=s+(e-s)*sum(L[:i-a])/sum(L)
P=[0]
def take(w):
    i=P[0]
    if w=="1917.": P[0]+=3; return max(0,T[i]-.07)
    assert nn(TX[i])==nn(w),(w,TX[i],i); P[0]+=1; return max(0,T[i]-.07)
# --- natpisi kao slike: zlatna folija, vez, urez u srebru
def slovo(t,px,kind):
    k=hashlib.md5(f"{t}|{px}|{kind}|5".encode()).hexdigest()[:12]; p=f"img/t/{k}.png"; pad=int(.14*px)
    f=ImageFont.truetype(F,px); l,a,r,b=f.getbbox(t,anchor="ls"); S=(r-l+2*pad,b-a+2*pad)
    if not os.path.exists(p):
        os.makedirs("img/t",exist_ok=True); m=Image.new("L",S,0); ImageDraw.Draw(m).text((pad-l,pad-a),t,font=f,fill=255,anchor="ls"); A=np.asarray(m).astype(np.float32)/255
        yy=(np.arange(S[1])[:,None]-(pad-a-CAP*px))/(CAP*px); h=np.asarray(m.filter(ImageFilter.GaussianBlur(px*.014))).astype(np.float32)/255; gy,gx=np.gradient(h); e=(gy+.5*gx)*px*.035
        if kind=="urez":      # tamno udubljenje, svetla donja ivica
            lo=np.asarray(m.filter(ImageFilter.GaussianBlur(px*.012))).astype(np.float32)/255; sv=np.clip(np.roll(lo,int(px*.022),0)-A,0,1); al=np.clip(A*.95+sv*.9,0,1)
            c=np.where((A>.4)[...,None],np.array([22,13,7])*(1+np.clip(e,-.5,.9))[...,None],np.array([255,232,190])); O=np.dstack([c,al*255])
        else:
            st=[(-.3,(255,247,214)),(.35,(250,208,120)),(.62,(222,160,66)),(1.1,(255,214,130))]; c=np.dstack([np.interp(yy,[s[0] for s in st],[s[1][q] for s in st]).repeat(S[0],1) for q in range(3)])
            c=c*(1+np.clip(e,-.35,.35))[...,None]
            if kind=="vez": X,Y=np.meshgrid(np.arange(S[0]),np.arange(S[1])); u=(X*.35+Y)/(px*.034); c=c*(.62+.5*np.abs(np.sin(np.pi*u)))[...,None]; A=A*(.72+.28*(np.abs(np.sin(np.pi*u))>.25))
            O=np.dstack([c,A*255])
        Image.fromarray(np.clip(O,0,255).astype(np.uint8)).save(p,compress_level=3)
    return p,(l/px,a/px,r/px,b/px),pad/px
_a={}
def asp(n):
    if n not in _a: w,h=Image.open(f"img/{n}.png").size; _a[n]=w/h
    return _a[n]
E={"linear":lambda p:p,"inOutSine":lambda p:.5-.5*math.cos(math.pi*p),"outCubic":lambda p:1-(1-p)**3}
class Q:
    def __init__(s,id,b,bg,c0=(0,0,-10),c1=(0,0,-9.2),tr=.6,bz=6,ease="inOutSine",mid=(),hh=None,first=None):
        s.id,s.a,s.b=id,(Z[-1].b if Z else 0.),b; s.len=b-s.a; s.L=[]; s.n=0; s.x=[]; s.tr=tr; s.bz=bz; s.cam=[(0,c0,"linear"),*[(t-s.a,p,e) for t,p,e in mid],(s.len,c1,ease)]; s.end=None; s.T=[]; Z.append(s)
        s.m=s.pokrij(bz) if hh is None else hh; s.bgl=s.pun(bg)
    def t(s,x): return round(max(0,x-s.a),3)
    def at(s,t):
        k=s.cam
        for (t0,p0,_),(t1,p1,e) in zip(k,k[1:]):
            if t<=t1: q=E[e](max(0,t-t0)/(t1-t0)); return tuple(a+(b-a)*q for a,b in zip(p0,p1))
        return k[-1][1]
    def pokrij(s,z):
        m=1.
        for q in np.linspace(0,s.len,40):
            x,y,c=s.at(q); k=(D+z)/(z-c); u=D/(z-c); m=max(m,(1.04+abs(x)*u)/k,(HY*1.02+abs(y)*u)/HY/k)
        return m
    def add(s,**l): s.n+=1; l={"id":f"l{s.n}","edge":False,"shadow":False,"z":0,**l}; s.L.append(l); return l
    def pun(s,n,at=None,dur=.9):
        """Slika preko celog kadra; sledeca u istoj sceni se pretopi preko prethodne."""
        l=s.add(src=f"img/{n}.png",z=s.bz,pos=[0,0],screen_height=round(2*HY*s.m*max(1,.5625/asp(n)),4))
        if at is not None:
            l["enter"]={"preset":"fade","at":s.t(at),"duration":dur}
            for q in s.L:      # sjaj stare slike se gasi zajedno sa njom
                if re.search("e/(sjaj|meki)-",q.get("src","")) and "exit" not in q: q["exit"]={"preset":"fade","at":s.t(at),"duration":.5}
        return l
    def uv(s,u,v): return [round((u-.5)*2*s.m,4),round((.5-v)*2*HY*s.m,4)]
    def sjaj(s,u,v,h=.8,op=.5,c="topli",at=None,out=None,hz=None,z=None):
        """Plamen treperi: sjaj na mestu svece (u,v u slici)."""
        l=s.add(src=f"img/e/{'meki' if hz and hz<1 else 'sjaj'}-{c}.png",pos=s.uv(u,v),screen_height=h,z=s.bz-.01 if z is None else z,opacity=op,wiggle={"scale":.13,"pos":[.004,.006],"hz":hz or rnd.uniform(1.3,2.1),"phase":round(rnd.random(),2)})
        if at is not None: l["enter"]={"preset":"fade","at":s.t(at),"duration":.7}
        if out is not None: l["exit"]={"preset":"fade","at":s.t(out),"duration":.7}
        return l
    def lik(s,n,h,x,feet,z=1.5,dx=0,at=None):
        """Isecak stoji na tlu; vrednosti vaze za pocetak scene."""
        s.add(src="img/e/senka.png",pos=[x,feet+.02],screen_width=round(h*asp(n)*.95,3),z=z+.05,opacity=.85)
        l=s.add(src=f"img/{n}.png",pos=[x,feet+h/2],screen_height=h,z=z,wiggle={"rot_deg":.35,"hz":.16,"phase":.2})
        if dx: l["keyframes"]=[{"t":0,"offset":[0,0],"ease":"linear"},{"t":s.len,"offset":[dx,0],"ease":"inOutSine"}]
        return l
    def prah(s,n=16,up=True,c="prah",size=(.018,.05),op=.8,dur=(9,16),z=(-2,5)):
        for _ in range(n):
            zz=rnd.uniform(*z); x=rnd.uniform(-1,1); TT=rnd.uniform(*dur); t0=rnd.uniform(-TT*.8,s.len*.6); y0,y1=(-2,1.95) if up else (1.98,-2); w=rnd.uniform(-.35,.35); f=rnd.uniform(0,6); ks=[]
            a,b=max(0,t0),min(s.len+.6,t0+TT)
            for t in np.linspace(a,b,6): p=(t-t0)/TT; ks.append({"t":round(float(t),3),"offset":[round(w*p+.05*math.sin(p*7+f),3),round((y1-y0)*p,3)],"ease":"linear"})
            s.add(src=f"img/e/{c}.png",pos=[round(x,3),y0],screen_height=round(rnd.uniform(*size),3),z=round(zz,2),opacity=round(op*rnd.uniform(.6,1),2),keyframes=ks,**({"enter":{"preset":"fade","at":round(a,3),"duration":.5}} if t0>0 else {}))
    def magla(s,n=3,y=-.8,op=.5,h=1.1):
        for k in range(n):
            d=(-1)**k; s.add(src="img/e/magla.png",pos=[-.4*d,round(y+rnd.uniform(-.2,.2),3)],screen_height=round(h*rnd.uniform(.9,1.3),3),z=[5,4,3.2][k%3],opacity=round(op*.13*rnd.uniform(.7,1),2),keyframes=[{"t":0,"offset":[0,0],"ease":"linear"},{"t":round(s.len+.6,3),"offset":[round(d*rnd.uniform(.4,.7),2),.05],"ease":"linear"}])
    def kisa(s,op=.5):
        for j in (0,1):
            ks=[]; t=0
            while t<s.len+.6: ks+=[{"t":round(t,3),"offset":[0,0],"ease":"hold"},{"t":round(t+1.398,3),"offset":[-.48,-4.8],"ease":"linear"}]; t+=1.4
            s.add(src="img/e/kisa.png",pos=[.1+j*.48,j*4.8],screen_height=4.8,z=1,opacity=op,keyframes=ks)
    def zavesa(s,op=.7): s.pin(s.add(src="img/e/zavesa-gore-crna.png",pos=[0,.95],screen_width=3.3,z=-1.2,opacity=op))
    def udar(s,x,zoom=1.045,roll=.5):
        a=s.t(x); s.x+=[{"t":round(max(0,a-.02),3),"zoom":1,"roll_deg":0,"ease":"linear"},{"t":round(a+.09,3),"zoom":zoom,"roll_deg":roll,"ease":"outExpo"},{"t":round(a+.75,3),"zoom":1,"roll_deg":0,"ease":"inOutSine"}]
    def pin(s,l):
        """Natpis miruje na ekranu dok se kamera krece."""
        z=l["z"]; px,py=l["pos"]; N=max(2,int(s.len/.25)); ks=[]
        for i in range(N+1):
            t=s.len*i/N; x,y,c=s.at(t); k=(z-c)/(D+z); ks.append({"t":round(t,3),"scale":round(k,5),"offset":[round(px*(k-1)+x*D/(D+z),5),round(py*(k-1)+y*D/(D+z),5)],"ease":"linear"})
        l["keyframes"]=ks; return l
    def rec(s,w,x,y,f,at,out,kind="krem",enter="fade",dur=.3,pin=True,z=-1.5,sh=SH):
        if kind in("krem","bela"):
            l,t,r,b=[q/M for q in PF.getbbox(w,anchor="ls")]; o=dict(text={"content":w,"font":F,"color":CREAM},screen_height=round(f*(b-t+.12),4))
        else: p,(l,t,r,b),pad=slovo(w,int(min(420,max(90,f*540*1.5*(1.8 if kind=="urez" else 1)))),kind); o=dict(src=p,screen_height=round(f*(b-t+2*pad),4))
        ly=s.add(pos=[round(x+f*(l+r)/2,4),round(y-f*(t+b)/2,4)],z=z,shadow=sh,enter={"preset":enter,"at":s.t(at),"duration":dur},**o)
        if out: ly["exit"]={"preset":"fade","at":s.t(out),"duration":.22}
        return s.pin(ly) if pin else ly
    def kaz(s,txt,top=1.30,f=.158,g=.27,tiho=False,end=None,maxw=1.70,kind="zlato"):
        """Redovi odvojeni sa /. * zlatna folija, ! crvena traka. Vreme svake reci dolazi iz naracije."""
        rows=[]; 
        for r in txt.split("/"):
            r=r.strip(); k=r[0] if r[0] in "*!#" else ""; ws=r.lstrip("*!#").split(); rows.append((k,[(w,take(w)) for w in ws]))
        s.T.append((rows,top,f,g,tiho,end,maxw,kind))
    def slozi(s):
        for i,(rows,top,f,g,tiho,end,maxw,kind) in enumerate(s.T):
            out=end or (s.T[i+1][0][0][1][0][1]-.2 if i+1<len(s.T) else (s.b-.2 if s.b<END-1 else None)); y=top
            for k,ws in rows:
                sp=.27; tot=sum(wid(w) for w,_ in ws)+sp*(len(ws)-1); q=min(g if k else f,(maxw-(.18 if k in("!","#") else 0))/tot); dia=any(c in "ŠĐČĆŽ" for w,_ in ws for c in w); hd=(CAP+(.19 if dia else 0))*q
                if k in("!","#"): y-=.05
                y-=hd; x=-tot*q/2
                if k in("!","#"):
                    pp=.2*q; a=ws[0][1]; l=s.add(art={"kind":"shape","shape":"rect","color":CRV,"seed":3,"texture":.25,"jitter":.2},pos=[0,round(y+hd/2,4)],screen_width=round(tot*q+3.2*pp,3),screen_height=round(hd+2.3*pp,3),z=-1.45,shadow={"opacity":.6,"offset":.03,"softness":.06,"distance":.2},enter={"preset":"fade","at":s.t(a),"duration":.12})
                    if out: l["exit"]={"preset":"fade","at":s.t(out),"duration":.22}
                    s.pin(l)
                    if k=="!": FX.append(("kapija",a+.05,.8)); s.udar(a)
                for w,a in ws: s.rec(w,x,y,q,a,out,{"*":kind,"!":"krem","#":"krem","":"krem"}[k],enter="fade" if tiho or k!="!" else "drop_in",dur=.42 if tiho else .24,sh=False if k in("!","#") else SH); x+=(wid(w)+sp)*q
                y-=.075 if k not in("!","#") else .11
    def odsjaj(s,y,w,at):
        l=s.pin(s.add(src="img/e/sjaj-topli.png",pos=[0,round(y,3)],screen_height=round(w*.62,3),z=-1.3,opacity=.34,enter={"preset":"fade","at":s.t(at),"duration":.15},exit={"preset":"fade","at":s.t(at+.35),"duration":1.0}))
    def build(s):
        s.slozi(); c=[{"t":round(t,3),"pos":[round(q,4) for q in p],"ease":e} for t,p,e in s.cam]+s.x; c.sort(key=lambda k:k["t"]); o={"id":s.id,"end":round(s.b,3),"camera":{"dof":{"aperture":0},"keyframes":c},"layers":s.L}
        if s.tr and len(Z)>1 and s is not Z[0]: o["transition_in"]={"type":"crossfade","duration":s.tr}
        return o
