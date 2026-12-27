"""Ada Kale, ceo film. python film.py -> scenario.json + audio/efekti.wav. Slike: slike.py (ilustracije) i priprema.py (arhiva)."""
import json,re,wave,math,hashlib,difflib,os,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
F="assets/fonts/Roboto-Black.ttf"; M=400; PF=ImageFont.truetype(F,M); CAP=.711; D=10.; HY=16/9; END=123.6
CREAM,CRV="#FFF1DA","#97101F"; SH={"opacity":.8,"offset":.012,"softness":.03,"distance":.05}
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
# rec koju je prepoznavanje pocelo u tisini pomera se na pravi pocetak glasa
_w=wave.open("audio/naracija.wav"); _x=np.frombuffer(_w.readframes(_w.getnframes()),"<i2").astype(np.float32)/32768; _h=_w.getframerate()//50; _e=20*np.log10(np.sqrt((_x[:len(_x)//_h*_h].reshape(-1,_h)**2).mean(1))+1e-6)>-42
for _i,_t in enumerate(T):
    k=int(_t*50); lim=int((T[_i+1] if _i+1<len(T) else _t+1)*50)-4
    if not _e[k:k+8].any():
        while k<lim and not _e[k:k+3].all(): k+=1
        T[_i]=round(k/50,2)
P=[0]
def take(w):
    i=P[0]; assert nn(TX[i])==nn(w),(w,TX[i],i); P[0]+=1; return max(0,T[i]-.07)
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
            r=r.strip(); k=r[0] if r[0] in "*!" else ""; ws=r.lstrip("*!").split(); rows.append((k,[(w,take(w)) for w in ws]))
        s.T.append((rows,top,f,g,tiho,end,maxw,kind))
    def slozi(s):
        for i,(rows,top,f,g,tiho,end,maxw,kind) in enumerate(s.T):
            out=end or (s.T[i+1][0][0][1][0][1]-.2 if i+1<len(s.T) else (s.b-.2 if s.b<END-1 else None)); y=top
            for k,ws in rows:
                sp=.27; tot=sum(wid(w) for w,_ in ws)+sp*(len(ws)-1); q=min(g if k else f,(maxw-(.18 if k=="!" else 0))/tot); dia=any(c in "ŠĐČĆŽ" for w,_ in ws for c in w); hd=(CAP+(.19 if dia else 0))*q
                if k=="!": y-=.05
                y-=hd; x=-tot*q/2
                if k=="!":
                    pp=.2*q; a=ws[0][1]; l=s.add(art={"kind":"shape","shape":"rect","color":CRV,"seed":3,"texture":.25,"jitter":.2},pos=[0,round(y+hd/2,4)],screen_width=round(tot*q+3.2*pp,3),screen_height=round(hd+2.3*pp,3),z=-1.45,shadow={"opacity":.6,"offset":.03,"softness":.06,"distance":.2},enter={"preset":"fade","at":s.t(a),"duration":.12})
                    if out: l["exit"]={"preset":"fade","at":s.t(out),"duration":.22}
                    s.pin(l); FX.append(("kapija",a+.05,1)); s.udar(a)
                for w,a in ws: s.rec(w,x,y,q,a,out,{"*":kind,"!":"krem","":"krem"}[k],enter="fade" if tiho or k!="!" else "drop_in",dur=.42 if tiho else .24,sh=False if k=="!" else SH); x+=(wid(w)+sp)*q
                y-=.075 if k!="!" else .11
    def odsjaj(s,y,w,at):
        l=s.pin(s.add(src="img/e/sjaj-topli.png",pos=[0,round(y,3)],screen_height=round(w*.62,3),z=-1.3,opacity=.34,enter={"preset":"fade","at":s.t(at),"duration":.15},exit={"preset":"fade","at":s.t(at+.35),"duration":1.0}))
    def build(s):
        s.slozi(); c=[{"t":round(t,3),"pos":[round(q,4) for q in p],"ease":e} for t,p,e in s.cam]+s.x; c.sort(key=lambda k:k["t"]); o={"id":s.id,"end":round(s.b,3),"camera":{"dof":{"aperture":0},"keyframes":c},"layers":s.L}
        if s.tr and len(Z)>1 and s is not Z[0]: o["transition_in"]={"type":"crossfade","duration":s.tr}
        return o

def foto(s,n,w=2.7,y=-.28,dx=.14,at=None,z=2.2,dy=0):
    """Arhivska fotografija kao siroka traka preko svoje zamucene kopije; polako klizi."""
    if at is not None: s.pun(f"a/{n}-bg",at,.5)
    l=s.add(src=f"img/a/{n}-m.png",pos=[round(-dx/2,3),y],screen_width=w,z=z,keyframes=[{"t":0,"offset":[0,0],"ease":"linear"},{"t":round(s.len+.6,3),"offset":[dx,dy],"ease":"linear"}])
    if at is not None: l["enter"]={"preset":"fade","at":s.t(at),"duration":.5}
    return l
def broj(s,txt,n,y=1.0,f=.42,rot=-2):
    """n izgovorenih reci -> jedna godina na crvenoj traci."""
    a=take(TX[P[0]]); [take(TX[P[0]]) for _ in range(n-1)]; W0=wid(txt)*f; out=s.b-.2
    for l in (s.add(art={"kind":"shape","shape":"rect","color":CRV,"seed":3,"texture":.25,"jitter":.2},pos=[0,round(y+CAP*f/2,4)],screen_width=round(W0+.26,3),screen_height=round(CAP*f+.19,3),z=-1.45,shadow={"opacity":.6,"offset":.03,"softness":.06,"distance":.2},enter={"preset":"fade","at":s.t(a),"duration":.12}),): l["exit"]={"preset":"fade","at":s.t(out),"duration":.22}; s.pin(l)
    s.rec(txt,-W0/2,y,f,a,out,enter="drop_in",dur=.22,sh=False); FX.append(("kapija",a+.05,1)); s.udar(a); return a
def let(s,n,p0,p1,luk,a,TT,h,s0=1,s1=1,nagib=.35,op=1,z=.5):
    """Jedrenje: jedna blaga kriva, stalna brzina, bez mahanja."""
    P0,P2=np.array(p0,float),np.array(p1,float); P1=(P0+P2)/2+np.array([0,luk]); u=np.linspace(0,1,801)[:,None]; B=(1-u)**2*P0+2*u*(1-u)*P1+u**2*P2
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))]; sm=1 if P2[0]>P0[0] else -1; K=[]
    for i in range(31):
        x,y=[float(np.interp(d[-1]*i/30,d,B[:,j])) for j in (0,1)]; v=float(np.interp(d[-1]*i/30,d,u[:,0])); q=2*(1-v)*(P1-P0)+2*v*(P2-P1)
        K.append({"t":round(a+TT*i/30,3),"offset":[round(x-p0[0],4),round(y-p0[1],4)],"rot_deg":round(nagib*float(np.degrees(np.arctan2(q[1],abs(q[0]))))*sm,2),"scale":round(s0+(s1-s0)*i/30,4),"ease":"linear"})
    return s.add(src=f"img/a/pt{n}{'' if sm>0 else 'l'}.png",pos=list(p0),screen_height=h,z=z,opacity=op,keyframes=K)
def svici(s,n=22,y0=-1.5,y1=.5):
    """Svici: topla svetla koja lutaju i trepere."""
    for i in range(n):
        x,y=rnd.uniform(-.95,.95),rnd.uniform(y0,y1); f=rnd.uniform(0,6); w=rnd.uniform(.05,.16); KK=[{"t":round(float(t),2),"offset":[round(w*math.sin(t*.8+f),3),round(w*math.sin(t*1.1+f*2)+.03*t,3)],"ease":"inOutSine"} for t in np.arange(0,s.len+1.2,.6)]
        s.add(src="img/e/sjaj-topli.png",pos=[round(x,3),round(y,3)],screen_height=round(rnd.uniform(.05,.13),3),z=round(rnd.uniform(-1,4),2),opacity=round(rnd.uniform(.6,1),2),keyframes=KK,wiggle={"scale":.35,"hz":round(rnd.uniform(.5,1.1),2),"phase":round(rnd.random(),2)})
def latice(s,n=14,boja="b"):
    for i in range(n):
        TT=rnd.uniform(5,9); t0=rnd.uniform(-4,s.len*.7); x=rnd.uniform(-1.2,.8); w=rnd.uniform(.2,.6); f=rnd.uniform(0,6); a,b=max(0,t0),min(s.len+.6,t0+TT); ks=[{"t":round(float(t),3),"offset":[round(w*(t-t0)/TT+.07*math.sin((t-t0)*1.3+f),3),round(-3.9*(t-t0)/TT,3)],"rot_deg":round(40*math.sin((t-t0)*.9+f),1),"ease":"linear"} for t in np.linspace(a,b,8)]
        s.add(src=f"img/a/lat{boja}{i%12}.png",pos=[round(x,3),1.95],screen_height=round(rnd.uniform(.04,.09),3),z=round(rnd.uniform(-1.4,3),2),opacity=.9,keyframes=ks,**({"enter":{"preset":"fade","at":round(a,3),"duration":.3}} if t0>0 else {}))

# ============ 1  oprostaj
s=Q("ugao",2.55,"b01",(0,0,-10),(.12,-.10,-8.2)); s.pun("b01-b",1.3,.5); s.zavesa(1); s.kaz("„POLJUBILA SAM / *ČETIRI UGLA KUĆE,",g=.33,f=.2)
s=Q("vrata",4.95,"b02",(0,0,-10),(.04,-.22,-7.8),tr=.5); s.prah(16); s.zavesa(.9); s.kaz("VRATA OSTAVILA / *OTVORENA",g=.31,f=.19)
s=Q("otisla",8.15,"b03",(0,0,-10),(.05,-.12,-8.7)); s.magla(3,-.7,.6); s.zavesa(.4); s.kaz("I OTIŠLA / *SA SUZAMA / *U OČIMA.“",g=.32,f=.2,tiho=True)
# ============ 2  danas
s=Q("dno",10.4,"b04-b",(.08,0,-10),(-.04,-.2,-8.6),tr=.9); s.prah(26,c="prah",op=.5); s.zavesa(.4); s.kaz("TAMO GDE JE BILA / *TA KUĆA,",g=.36,f=.19,tiho=True); FX.append(("more",8.0,4.2))
s=Q("dunav",12.2,"b04",(0,0,-10),(0,-.1,-8.9),tr=.8); s.magla(3,-.2,.6); s.zavesa(.4); s.kaz("DANAS JE / *DUNAV.",g=.46,f=.2,tiho=True)
# ============ 3  ostrvo
s=Q("ada",14.65,"a/16",(-.32,0,-10),(.16,-.12,-8.8),tr=.9); s.zavesa(.9); s.kaz("ZVALO SE / *ADA KALE.",g=.40,f=.2)
s=Q("tursko",17.75,"a/28-bg",(0,0,-10),(0,0,-9.2),tr=.5); foto(s,"28",3.5,-.52,.36); s.kaz("TURSKO OSTRVO, / NADOMAK / *SRPSKE OBALE,",f=.2,g=.30)
s=Q("tekija",20.15,"a/17-bg",(0,0,-10),(0,0,-9.0),tr=.5); foto(s,"17",3.5,-.42,-.3); s.kaz("KOD / *TEKIJE.",g=.44,f=.22)
# ============ 4  Berlin
s=Q("berlin",26.0,"b05",(0,.12,-10),(.0,-.20,-7.6),tr=.6); s.sjaj(.08,.09,1.1,.5); s.sjaj(.88,.93,1.0,.4); s.zavesa(.6); a=broj(s,"1878.",4,y=1.02); s.L[-1]["exit"]["at"]=s.L[-2]["exit"]["at"]=s.t(22.1)
s.kaz("VELIKE SILE SU / *U BERLINU",g=.32,f=.2); s.kaz("CRTALE NOVU / *KARTU BALKANA.",g=.26,f=.2)
s=Q("zaborav",30.1,"b05-b",(0,0,-10),(0,-.10,-8.2),tr=.8,ease="linear"); s.L.clear()   # mapa je video klip (mapa_klip.py), kadar po kadar
for i in range(len(os.listdir("img/map"))):
    if i/30>s.len+.5: break
    s.add(src=f"img/map/{i:03d}.jpg",z=6,pos=[0,0],screen_height=round(2*HY*1.004,4),**({"enter":{"preset":"cut","at":round((i-.5)/30,4)}} if i else {}))
s.zavesa(.7); s.kaz("A ADU KALE SU, / KAŽU, PROSTO / !ZABORAVILE.",g=.29,f=.2)
# ============ 5  uprava i sultan
s=Q("uprava",36.1,"b06",(-.22,-.05,-9.4),(.26,-.38,-7.9),mid=[(32.9,(-.25,-.38,-8.2),"inOutSine"),(34.0,(.24,-.38,-8.2),"inOutSine")]); s.prah(12); s.zavesa(1); s.kaz("UPRAVU JE PREUZELA / *AUSTROUGARSKA."); s.kaz("ALI LJUDI SU OSTALI / *SULTANOVI / *PODANICI.",g=.30)
s=Q("bez",40.5,"a/10-bg",(0,0,-10),(0,-.05,-8.9),tr=.5); foto(s,"10",2.9,-.62,.3); s.kaz("!BEZ POREZA. / !BEZ CARINE. / !BEZ VOJNOG ROKA.",top=1.42,g=.25,maxw=1.6)
# ============ 6  zivot
s=Q("dzamija",41.75,"a/13-bg",(0,0,-10),(0,0,-9.3),tr=.4); foto(s,"13",2.5,-.35,.14); s.kaz("*DŽAMIJA,",g=.36,top=1.15)
s=Q("carsija",43.7,"b07",(0,0,-10),(0,-.2,-8.0),tr=.4); s.prah(14); s.zavesa(1); s.kaz("*ČARŠIJA, / *KALDRMA.",g=.33)
s=Q("ratluk",44.65,"b08",(0,-.1,-9.8),(0,-.30,-8.8),tr=.3); s.prah(18); s.zavesa(.4); s.kaz("*RATLUK,",g=.42,top=1.15)
s=Q("ruze",47.0,"b09",(0,0,-10),(0,-.28,-8.4),tr=.35); latice(s,8,"r"); s.zavesa(.9); s.kaz("*SMOKVE,",g=.36,end=45.55); s.kaz("DŽEM / *OD RUŽA.",g=.36,f=.24)
s=Q("sverc",49.2,"b10",(0,0,-10),(0,-.22,-8.6),tr=.5); s.sjaj(.27,.76,.9,.6); s.magla(2,-.3,.4); s.kaz("I ŠVERC, / *NARAVNO.",g=.36,f=.24); FX.append(("more",47.0,2.4))
s=Q("svici",51.35,"b11",(0,0,-10),(0,-.22,-8.6),tr=.7); svici(s); s.zavesa(.3); s.kaz("A DECA SU UVEČE / *HVATALA SVICE",g=.29,f=.19)
s=Q("celo",53.7,"b11-b",(0,-.1,-9.6),(.05,-.2,-8.4),tr=.5); s.pun("b11-c",52.0,.5); svici(s,18); s.kaz("I LEPILA IH / *NA ČELO.",g=.38,f=.2,tiho=True)
# ============ 7  carstvo, 1963
s=Q("carstvo",55.75,"b12",(-.06,0,-10),(.06,-.18,-8.8),tr=.8); s.magla(2,-.1,.4); s.zavesa(.4); s.kaz("CARSTVO JE / *NESTALO.",g=.38,f=.2); FX.append(("more",53.6,2.6))
s=Q("ostalo",58.05,"a/50",(-.12,0,-10),(.12,-.1,-9.0),tr=.7); s.zavesa(1); s.kaz("OSTRVO JE / *OSTALO.",g=.42,f=.2)
s=Q("god63",60.6,"a/19-bg",(0,0,-10),(0,0,-9.0),tr=.5); foto(s,"19",2.75,-.42,-.2); s.kaz("ONDA JE,",top=1.45,f=.18); broj(s,"1963.",4,y=.88)
s=Q("imam",63.15,"b13",(0,0,-10),(0,-.12,-8.3),tr=.6); s.prah(14); s.kaz("IMAM U DŽAMIJI",f=.2,end=61.6); s.pun("b13-b",61.65,.6); s.zavesa(.3); s.kaz("PROČITAO / *OBAVEŠTENJE.",g=.29,f=.2,tiho=True)
s=Q("brana",65.8,"b14",(-.14,0,-10),(.12,0,-8.6),tr=.6); s.magla(2,-.2,.5); s.zavesa(.4); s.kaz("RUMUNIJA I JUGOSLAVIJA / GRADE / *BRANU.",g=.44,f=.17); FX.append(("bura",63.0,2.9))
s=Q("potop",68.6,"a/53",(.20,0,-10),(-.1,-.1,-8.8),tr=.6); s.zavesa(.8); s.kaz("OSTRVO ĆE BITI / !POTOPLJENO.",g=.29,f=.2)
# ============ 8  odlazak
s=Q("odlazak",72.35,"b15",(.1,0,-10),(0,-.22,-8.6),tr=.9); s.magla(3,-.2,.5); s.zavesa(.4); s.kaz("OKO / *ŠEST STOTINA LJUDI",g=.27,f=.2,tiho=True,end=70.0); s.pun("b15-b",70.1,.9); s.kaz("SPAKOVALO JE / *CEO ŽIVOT.",g=.31,f=.2,tiho=True)
s=Q("grobovi",74.75,"b16",(.1,0,-10),(-.05,-.2,-8.8),tr=.9); s.magla(3,-.5,.6); s.zavesa(.4); s.pun("b16-b",73.3,.7); s.kaz("PRESELILI SU / *I GROBOVE.",g=.34,f=.2,tiho=True); FX.append(("zvono",73.4,.6))
# ============ 9  povratak
s=Q("povratak",78.55,"a/01-bg",(0,0,-10),(0,-.12,-7.4),tr=.8); foto(s,"01",2.7,-.62,.06); s.kaz("JEDNA PORODICA / SE POSLE VRATILA,",f=.19,tiho=True); s.kaz("SAMO / *DA VIDI.",g=.36,f=.2,tiho=True)
s=Q("soba",80.55,"b18",(-.1,0,-10),(.1,-.12,-8.6),tr=.7); s.prah(12); latice(s,6); s.zavesa(.3); s.kaz("KUĆA JE / *JOŠ STAJALA.",g=.32,f=.2,tiho=True)
s=Q("kruska",82.45,"b17",(-.12,0,-10),(-.02,-.15,-8.8),tr=.8); latice(s,14); s.zavesa(1); s.zavesa(.5); s.kaz("KRUŠKA JE BILA / *U CVATU.",g=.38,f=.2,tiho=True)
s=Q("sestra",86.8,"b17-b",(0,0,-10),(-.05,-.10,-8.0),tr=.7); latice(s,20); s.zavesa(1); s.kaz("SESTRA SE POPELA / NA DRVO",f=.19,tiho=True); s.kaz("*I ZAPLAKALA.",g=.29,tiho=True)
# ============ 10  rusenje i voda
s=Q("dinamit",90.35,"b19",(0,0,-10),(.0,-.12,-8.5),tr=.6); s.zavesa(.4); s.udar(87.15,1.05,.7); FX.append(("grom",87.1,1)); s.kaz("KUĆE I MINARET",f=.2,end=88.0); s.pun("b19-b",88.05,.5); s.kaz("SRUŠENI SU / !DINAMITOM.",g=.30,f=.2)
s=Q("voda",92.85,"a/23",(-.15,0,-10),(.18,-.05,-8.9),tr=.8); s.zavesa(.8); s.kaz("A ONDA JE / *DOŠLA VODA.",g=.33,f=.2,tiho=True); FX.append(("more",90.3,5.6))
s=Q("covek",95.9,"b20",(0,0,-10),(0,-.15,-8.8),tr=.8); s.zavesa(.4); s.pun("b20-b",94.2,.8); s.kaz("ČOVEK KOJI JE GLEDAO / SA OBALE",f=.18,tiho=True); s.kaz("*ZAPAMTIO / *JE OVO:",g=.33,tiho=True)
# ============ 11  vrhunac
def gnezda(s,L):
    for x,y,h,z,dx,dy,ph in L: s.add(src="img/a/gnezdo.png",pos=[x,y],screen_height=h,z=z,wiggle={"rot_deg":2.2,"pos":[.0,.014],"hz":.27,"phase":ph},keyframes=[{"t":0,"offset":[0,0],"ease":"linear"},{"t":round(s.len+.8,3),"offset":[dx,dy],"ease":"linear"}])
s=Q("gnezda",99.05,"b21",(0,0,-10),(.03,-.22,-8.7),tr=.9); s.magla(2,-.1,.4); s.zavesa(.4); s.kaz("HILJADE / *PTIČJIH GNEZDA / PLUTALE SU / *DUNAVOM.",f=.19,g=.30,tiho=True); FX.append(("more",95.8,9.0))
s=Q("ptice",102.45,"b22",(0,0,-10),(-.04,.05,-8.9),tr=.8); s.zavesa(.4)
for q in [(1,(-1.45,-.35),(1.45,.35),.45,-1.2,5.6,.30),(3,(1.4,.0),(-1.45,-.3),.4,-.6,5.4,.22),(2,(-1.4,-.75),(1.45,-.45),-.3,.3,5.0,.26),(1,(1.45,-.55),(-1.4,.1),.3,.9,5.2,.18),(2,(-1.4,.1),(1.4,-.2),.35,-2.4,6.4,.16)]: let(s,*q)
s.kaz("A IZNAD NJIH, / *IZBEZUMLJENE / *PTICE.",g=.31,f=.2,tiho=True)
s=Q("tisina",105.1,"b21-b",(0,.02,-10),(0,-.34,-8.1),tr=1.0,ease="linear"); s.magla(2,.1,.4)
# ============ 12  zavicaj
s=Q("domovina",109.85,"a/54",(.26,0,-10),(-.20,-.08,-8.7),tr=1.0); s.zavesa(.8); s.kaz("„SVI IMAJU / *DOMOVINU“,",g=.32,f=.2,tiho=True); s.kaz("REKLA JE JEDNA ŽENA / SA OSTRVA.",f=.17,tiho=True)
s=Q("mesto",114.55,"b23",(0,0,-10),(.05,-.16,-8.5),tr=.9); s.magla(2,-.2,.4); s.zavesa(.4); s.kaz("JA NE MOGU DA POKAŽEM / MUŽU I DECI",f=.18,tiho=True); s.kaz("*MESTO / *GDE SAM RASLA.“",g=.30,tiho=True)
# ============ 13  svrati
s=Q("kuca",117.95,"b24",(-.08,0,-10),(-.10,-.15,-8.6),tr=1.0); s.sjaj(.22,.61,.9,.45,hz=.3); s.pun("b24-b",116.75,.8); s.prah(12); s.zavesa(1); s.zavesa(.6); s.kaz("AKO KUĆA / TVOG DETINJSTVA / *JOŠ STOJI,",g=.32,f=.19,tiho=True)
s=Q("svrati",END,"b24-c",(0,0,-10),(-.06,-.25,-8.0),tr=.7); s.prah(18); s.zavesa(1); s.zavesa(.6); s.kaz("*SVRATI.",g=.46,tiho=True); s.kaz("MAKAR SAMO / *DA JE VIDIŠ.",g=.31,f=.2,tiho=True)
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/ada-kale-sirovo.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","gain_db":-5},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-11.5,"duck":{"under":"vo","amount_db":-9,"release":.8}}]},
 "style":{"grain":.03,"vignette":.22,"paper_edge":None,"background":"#05070C"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False)
# --- efekti: tihi, sinteticki
sr=24000; o=np.zeros(int((END+3)*sr)); r=np.random.default_rng(1)
def sum_(d,lo,hi):
    n=int(d*sr); X=np.fft.rfft(r.normal(0,1,n)); q=np.fft.rfftfreq(n,1/sr); X*=np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/np.log((hi/lo)**.5))**2); y=np.fft.irfft(X,n); return y/np.abs(y).max()
def fx(k,t,g):
    if k in("more","bura"): d=g; u=np.arange(int(d*sr))/sr; y=sum_(d,150,900 if k=="more" else 1400)*(.55+.45*np.sin(2*np.pi*u/3.4))*np.minimum(1,np.minimum(u/.8,(d-u)/.8))*(.13 if k=="more" else .2)
    elif k=="grom": u=np.arange(int(3.2*sr))/sr; y=(sum_(3.2,30,160)*np.exp(-u*1.5)+.4*sum_(3.2,120,700)*np.exp(-u*2.6))*.5*np.minimum(1,u/.02)*g
    elif k=="nit": d=g; u=np.arange(int(d*sr))/sr; y=sum_(d,2500,6000)*(np.maximum(0,np.sin(2*np.pi*u/.8))**3)*.035
    elif k=="zvono": u=np.arange(int(4*sr))/sr; y=sum(np.sin(2*np.pi*q*u)*a*np.exp(-u*c) for q,a,c in((220,.5,1),(441,.3,1.4),(587,.2,2),(1180,.08,3)))*.16*g*np.minimum(1,u/.01)
    elif k=="kapija": u=np.arange(int(.9*sr))/sr; y=(np.sin(2*np.pi*(52*u+.6*(1-np.exp(-u*25))))*np.exp(-u*6)+.25*sum_(.9,120,500)*np.exp(-u*16))*.5*np.minimum(1,u/.004)
    else: u=np.arange(int(.05*sr))/sr; y=sum_(.05,3000,7000)*np.sin(np.pi*u/.05)*.045
    i=int(t*sr); y=y[:len(o)-i]; o[i:i+len(y)]+=y
for q in FX: fx(*q)
f=wave.open("audio/efekti.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(END*sr)],-1,1)*32000).astype(np.int16).tobytes())
print(END,"s",len(Z),"scena",sum(len(z.L) for z in Z),"slojeva"); json.dump([[z.id,z.a,z.b] for z in Z],open("build/scene.json","w"))
