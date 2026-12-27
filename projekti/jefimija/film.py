"""Jefimija, ceo film. python film.py -> scenario.json + audio/efekti.wav. Slike: ChatGPT; vez Pohvale je pravi snimak."""
import json,re,wave,math,hashlib,difflib,os,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
F="assets/fonts/Roboto-Black.ttf"; M=400; PF=ImageFont.truetype(F,M); CAP=.711; D=10.; HY=16/9; END=127.2
CREAM,CRV="#FFF1DA","#97101F"; SH={"opacity":.8,"offset":.012,"softness":.03,"distance":.05}
rnd=random.Random(7); FX=[]; Z=[]
wid=lambda t:PF.getlength(t)/M
# --- vreme svake reci iz naracije
nn=lambda s:re.sub(r"\W+","",s.lower())
W=json.load(open("audio/naracija-v3.words.json",encoding="utf8")); W=W if isinstance(W,list) else W["words"]
TX=open("naracija.txt",encoding="utf8").read().split(); T=[0.]*len(TX)
for op,a,b,c,d in difflib.SequenceMatcher(None,[nn(x) for x in TX],[nn(x["word"]) for x in W],autojunk=False).get_opcodes():
    for i in range(a,b):
        if b-a==d-c: T[i]=W[c+i-a]["start"]
        else: s,e=W[c]["start"],W[d-1]["end"]; L=[len(x)+1 for x in TX[a:b]]; T[i]=s+(e-s)*sum(L[:i-a])/sum(L)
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
# --- zlatna nit: kriva isecena na parcice koji se pale jedan za drugim
def nit(s,pts,t0,t1,z=0,w=.016,n=48,tag="n",out=None):
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); C=[]
    for i in range(1,len(p)-2):
        for u in np.linspace(0,1,60,endpoint=False): a,b,c,d=p[i-1:i+3]; C.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    C=np.array(C+[p[-2]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; R=540; os.makedirs("img/n",exist_ok=True); g=lambda q:np.array([np.interp(q,d,C[:,0]),np.interp(q,d,C[:,1])]); K=[]
    for i in range(n):
        a,b=d[-1]*i/n,d[-1]*(i+1)/n; q=np.array([g(v) for v in np.linspace(a,b+.004,14)]); x0,y1=q.min(0)[0]-2*w,q.max(0)[1]+2*w; x1,y0=q.max(0)[0]+2*w,q.min(0)[1]-2*w; k=3; S=(int((x1-x0)*R*k),int((y1-y0)*R*k)); im=Image.new("RGBA",S,(255,205,110,0)); dr=ImageDraw.Draw(im); X=[((u-x0)*R*k,(y1-v)*R*k) for u,v in q]
        for ww,col in((w,(120,72,20,255)),(w*.74,(222,160,62,255)),(w*.34,(255,232,160,255))):
            dr.line(X,fill=col,width=max(1,int(ww*R*k)),joint="curve")
            for e in (X[0],X[-1]): r=ww*R*k/2; dr.ellipse([e[0]-r,e[1]-r,e[0]+r,e[1]+r],fill=col)
        im=im.resize((S[0]//k,S[1]//k),Image.LANCZOS); f=f"n/{tag}{i:02d}"; im.save(f"img/{f}.png"); ta=t0+(t1-t0)*i/n
        l=s.add(src=f"img/{f}.png",pos=[round((x0+x1)/2,4),round((y0+y1)/2,4)],screen_height=round(y1-y0,4),z=z,enter={"preset":"cut","at":s.t(ta)})
        if out: l["exit"]={"preset":"fade","at":s.t(out+.02*i),"duration":.3}
    o=g(0)
    for i in range(n+1): v=g(d[-1]*i/n)-o; K.append({"t":s.t(t0+(t1-t0)*i/n),"offset":[round(v[0],4),round(v[1],4)],"ease":"linear"})
    s.add(src="img/e/sjaj-topli.png",pos=[round(o[0],4),round(o[1],4)],screen_height=.42,z=z-.01,opacity=.9,keyframes=K,enter={"preset":"fade","at":s.t(t0),"duration":.2},exit={"preset":"fade","at":s.t(t1+.1),"duration":.8})
def tam(n,k=.62,sat=.85):
    o=f"{n}-t"
    if not os.path.exists(f"img/{o}.png"):
        im=Image.open(f"img/{n}.png").convert("RGBA"); a=im.getchannel("A"); b=a.getbbox(); r=ImageEnhance.Brightness(ImageEnhance.Color(im.convert("RGB")).enhance(sat)).enhance(k); r.putalpha(a); r.crop(b).save(f"img/{o}.png")
    return o
if not os.path.exists("img/pohvala.png"):
    im=Image.open("izvori/pohvala.jpg").convert("RGB").transform((570,765),Image.QUAD,(24,16,16,760,578,776,584,16),Image.BICUBIC); im=im.resize((im.width*3,im.height*3),Image.LANCZOS).filter(ImageFilter.UnsharpMask(4,70,2)); im=ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.5)).enhance(1.12); im.save("img/pohvala.png")
JEL,JEL2,KLE,SED=tam("L-jelena",.62),tam("L-jelena-b",.5),tam("L-kleci",.9),tam("L-sedi",.8); CAM=tam("P-camac",.8); MAC=tam("P-mac",.6); BOZ=tam("P-bozuri",.62)

# ============ 1  udica
s=Q("kapija1",2.95,"majka-kapija",(0,.05,-10),(-.10,-.32,-7.4)); s.magla(2,-1.45,.4,.8); s.sjaj(.22,.655,.5); s.sjaj(.855,.65,.5); s.zavesa(.5); s.kaz("VERUJE SE / DA OVA MAJKA / *NIKADA NIJE VIDELA",g=.24)
s=Q("grob1",4.5,"crkva",(0,0,-10),(0,-.15,-8.9),tr=.5); s.sjaj(.17,.66,.8); s.sjaj(.37,.70,.5); s.prah(12); s.zavesa(.5); s.kaz("*GROB / SVOG DETETA.",g=.42,f=.2)
# ============ 2  ko je
s=Q("jelena",6.45,"dvor",(.14,0,-10),(-.10,-.05,-8.8)); s.sjaj(.85,.385,.5); s.lik(JEL,1.75,.05,-1.62); s.prah(14); s.zavesa(.4); s.kaz("ZVALA SE / *JELENA.",g=.42,f=.2)
s=Q("despot",11.15,"dvor-b",(-.16,0,-10),(.14,-.12,-8.5)); s.sjaj(.17,.61,.6); s.sjaj(.27,.33,.4); s.lik(JEL2,1.3,.30,-1.45,z=2.5); s.prah(14); s.zavesa(.4); s.kaz("BILA JE ŽENA / *DESPOTA UGLJEŠE, / GOSPODARA SERA."); 
# ============ 3  sin
s=Q("sin",12.9,"ruka-kolevka",(.05,0,-10),(-.05,-.15,-8.7)); s.sjaj(.87,.72,.9,.55); s.prah(12); s.kaz("RODILA JE / *SINA.",g=.46,f=.2)
s=Q("ime",15.85,"majka-sin",(0,0,-10),(.10,-.40,-7.6)); s.sjaj(.08,.60,.6); s.sjaj(.60,.50,1.7,.35,hz=.2); s.prah(18); s.zavesa(.4); s.kaz("DOBIO JE / OČEVO IME,",f=.2); s.kaz("*UGLJEŠA.",g=.36)
s=Q("krst",17.95,"krstenje",(-.1,0,-10),(.08,-.2,-8.6)); [s.sjaj(*q) for q in((.03,.585,.6),(.70,.56,.6),(.78,.565,.6))]; s.prah(14); s.kaz("A NA KRŠTENJU / I DAR:",f=.2)
s=Q("dar",21.2,"ruke-ikonica",(0,0,-10),(.02,-.35,-7.8)); s.sjaj(.10,.33,.7); s.sjaj(.52,.57,1.3,.3,hz=.3); s.prah(14); s.kaz("MALU DVOSTRUKU / *IKONICU.",g=.4)
s=Q("stih1",27.05,"ruke-ikonica-b",(-.05,-.1,-9.6),(.04,-.30,-7.9)); s.sjaj(.80,.42,.7); s.sjaj(.75,.455,.4); s.pun("krstenje-b",24.3); s.sjaj(.17,.56,.7,at=24.6); s.prah(16)
s.kaz("„MALE IKONE, / *NO VELIKI DAR“,",f=.2,g=.24,tiho=True); s.kaz("NAPISAĆE KASNIJE / NJEGOVA MAJKA.",f=.18,tiho=True)
# ============ 4  smrt
s=Q("krevetac",29.75,"krevetac",(.1,0,-10),(-.05,-.40,-7.9),tr=.9); s.sjaj(.095,.60,.8,.6,out=29.0); s.zavesa(.4); s.prah(8); s.kaz("IMAO JE NAJVIŠE / *ČETIRI GODINE",g=.27,tiho=True)
s=Q("cipelice",31.25,"ruke-cipelice",(0,-.1,-9.6),(0,-.45,-8.2),tr=.5); s.sjaj(.955,.48,.9); s.kaz("KADA JE / *UMRO.",g=.44,f=.2,tiho=True); FX.append(("zvono",30.35,.8))
s=Q("daleko",35.0,"put-b",(-.15,0,-10),(.12,-.1,-8.9),tr=.7); s.magla(3,-.5,.5); s.sjaj(.20,.52,.5); s.zavesa(.4); s.kaz("SAHRANILI SU GA / *DALEKO OD NJE,"); s.kaz("*U HILANDARU,",g=.32); FX.append(("more",31.3,3.9))
s=Q("dedin",37.0,"crkva-b",(.1,0,-10),(-.05,-.25,-8.7)); s.sjaj(.08,.64,1.0); s.sjaj(.12,.45,.8,.3,"plavi",hz=.2); s.prah(12); s.zavesa(.3); s.kaz("U GROBU / *NJENOG OCA.",f=.2,g=.32,tiho=True)
# ============ 5  zabrana
s=Q("kapija2",40.15,"kapija",(0,0,-10),(0,-.45,-7.2)); s.magla(3,-1.2,.6); s.sjaj(.06,.59,.6); s.sjaj(.94,.595,.6); s.zavesa(.4); s.kaz("A NA SVETU GORU / ŽENAMA JE ULAZ BIO / !ZABRANJEN.",g=.31)
s=Q("majkama",42.45,"kapija-b",(.1,0,-10),(-.05,-.2,-9.0),tr=.4); s.lik(JEL2,.92,.12,-1.62,z=2.5); s.magla(3,-1.1,.55); s.sjaj(.47,.625,.5); s.sjaj(.92,.58,.6); s.zavesa(.4); s.kaz("*I MAJKAMA.",g=.36,tiho=True)
s=Q("izmedju",44.3,"more",(0,0,-10),(0,0,-9.1),tr=.6); s.lik(JEL2,.62,0,-1.42,z=1.5); s.magla(2,-.2,.4); s.zavesa(.3); s.kaz("IZMEĐU NJE / I NJENOG DETETA",f=.2); FX.append(("more",42.5,2.2))
nit(s,[(.03,-1.05),(.22,-.75),(-.12,-.52),(.10,-.36),(.02,-.24)],42.7,44.1,z=3,w=.013,n=34,tag="a")
s=Q("zabrana",48.1,"ruka-kapija",(0,0,-10),(.06,-.35,-7.9),tr=.5); s.add(src="img/e/meki-topli.png",pos=s.uv(.6,.6),screen_height=2.2,z=5.9,opacity=.28,wiggle={"scale":.08,"hz":.3}); s.prah(10); s.kaz("STAJALA JE ZABRANA / !STARA ČETIRI VEKA.",g=.27)
# ============ 6  ikonica, urez
s=Q("uzela",53.35-1.9,"grudi",(.06,0,-10),(-.04,-.3,-8.1)); s.sjaj(.955,.41,.9); s.sjaj(.42,.56,1.1,.3,hz=.3); s.pun("grudi-b",50.55,.7); s.sjaj(.90,.555,.9,at=50.7); s.prah(12); s.kaz("ZATO JE UZELA / *NJEGOVU IKONICU.",tiho=True); s.kaz("ONU SA / *KRŠTENJA.",g=.32,tiho=True)
s=Q("srebro",53.85,"dleto-b",(-.1,0,-10),(.08,-.3,-8.3)); s.sjaj(.11,.575,1.0); s.prah(16); s.kaz("I U SREBRO JE DALA / *DA SE UREŽE")
s=Q("dleto",57.0,"dleto",(.05,-.05,-9.8),(.0,-.4,-7.7),tr=.5); s.sjaj(.13,.59,1.1); s.prah(14); s.kaz("ONO ŠTO NIJE MOGLA / DA MU KAŽE / *NA GROBU:",g=.32,tiho=True)
# urez: kamera cita levu, pa desnu plocu, pa se povuce
s=Q("urez",61.75,"ledja",(-.43,-.42,-5.7),(0,-.12,-9.6),tr=.8,bz=0,hh=1.03,mid=[(59.15,(-.43,-.55,-5.6),"inOutSine"),(59.95,(.40,-.55,-5.6),"inOutSine"),(60.95,(.40,-.55,-5.8),"linear")])
s.sjaj(.035,.27,.9,z=-.02); s.sjaj(.10,.40,.6,z=-.02); s.prah(12,z=(-3.5,-1))
def urezi(red,u,v,f):
    x=s.uv(u,v)[0]-wid(red)*f/2; y=s.uv(u,v)[1]; o=0; mesta=[]
    for w in red.split():
        a=take(w); i0=red.index(w,o); o=i0+len(w)
        for i,c in enumerate(w): t=a+i*.055; mesta.append(t); s.rec(c,x+wid(red[:i0+i+1])*f-wid(c)*f,y,f,t,None,"urez",enter="fade",dur=.1,pin=False,z=0,sh=False); FX.append(("urez",t,.6))
urezi("ŽALOST",.266,.645,.16); urezi("ZA NJIM",.266,.715,.16); urezi("NEPRESTANO",.266,.78,.113); urezi("GORI",.73,.645,.18); urezi("U SRCU",.73,.72,.18); urezi("MOME.",.73,.795,.18)
# ============ 7  put i prag
s=Q("brod",64.05,"put",(0,0,-10),(0,-.05,-9.4),tr=.8); s.magla(3,-.35,.5); s.sjaj(.5,.45,1.4,.3,"beli",hz=.15); FX.append(("more",61.8,2.6))
l=s.add(src=f"img/{CAM}.png",pos=[0,-1.02],screen_height=1.05,z=1,wiggle={"rot_deg":1.6,"pos":[.0,.018],"hz":.3},keyframes=[{"t":0,"offset":[0,0],"scale":1,"ease":"linear"},{"t":s.len,"offset":[.05,.42],"scale":.55,"ease":"linear"}],exit={"preset":"fade","at":s.t(62.95),"duration":.6})
for q in s.L: 
    if "magla" in q.get("src",""): q["exit"]={"preset":"fade","at":s.t(62.95),"duration":.6}
s.pun("camac-ikonica",63.0,.7); s.sjaj(.25,.70,.9,at=63.2)
s.zavesa(.4); s.kaz("ONDA JE IKONICU / *POSLALA NJEMU.",tiho=True)
s=Q("prag",66.35,"prag",(0,0,-10),(.02,-.3,-8.0),tr=.6); s.sjaj(.25,.57,.8); s.sjaj(.21,.45,.9,.4); s.prah(14); s.pun("prag-b",65.2,.7); s.kaz("PREŠLA JE PRAG / KOJI MAJKA / *NIJE SMELA.",g=.31,tiho=True,end=66.2)
# ============ TISINA
s=Q("tisina",69.55,"grob-ikonica",(0,0,-10),(.05,-.36,-7.9),tr=1.0,ease="linear"); s.sjaj(.665,.61,.8,.6); s.pun("grob-blizu",68.0,1.2); s.sjaj(.115,.57,1.1,.6,at=68.4); s.prah(8)
# ============ 8  gubici
s=Q("marica",72.8,"marica-b",(.14,0,-10),(-.10,-.15,-8.7),tr=1.0); s.magla(3,-.7,.7); s.sjaj(.355,.455,1.2,.35,hz=.2); s.zavesa(.4); s.kaz("USKORO JE NA MARICI / IZGUBILA / *I MUŽA.",g=.34); FX.append(("zvono",72.0,.6))
s=Q("mon",76.5,"celija-b",(-.08,0,-10),(.06,-.25,-8.7)); s.lik(KLE,1.05,-.08,-1.42,z=2); s.sjaj(.175,.50,.6); s.sjaj(.27,.43,.5); s.prah(14); s.zavesa(.3); s.kaz("ZAMONAŠILA SE.",f=.22,tiho=True); s.kaz("POSTALA JE / *JEFIMIJA.",f=.2,g=.40)
s=Q("lazar",78.9,"krusevac-b",(.08,0,-10),(.12,-.35,-8.2)); s.sjaj(.73,.64,1.0,.5); s.prah(34,False,"prah",(.012,.035),.95,(5,9)); s.zavesa(.4); s.kaz("UTOČIŠTE JOJ JE DAO / *KNEZ LAZAR.",g=.33)
s=Q("kosovo",81.45,"polje-b",(0,0,-10),(0,-.15,-8.8)); s.sjaj(.73,.51,1.3,.4,hz=.2)
s.add(src=f"img/{MAC}.png",pos=[0,-.72],screen_height=1.75,z=1.5); s.add(src=f"img/{BOZ}.png",pos=[-.12,-1.52],screen_height=.62,z=.8,wiggle={"rot_deg":1.,"hz":.25}); s.add(src=f"img/{BOZ}.png",pos=[.75,-1.68],screen_height=.62,z=-1,rot_deg=5,wiggle={"rot_deg":1.2,"hz":.22}); s.magla(2,-1.2,.5); s.zavesa(.3)
s.kaz("A ONDA JE I ON / !POGINUO.",f=.19,g=.36)
# ============ 9  vez
s=Q("vez",84.65,"vez",(-.08,0,-10),(.06,-.35,-8.2)); s.sjaj(.045,.45,1.0); s.pun("nit",83.15,.6); s.sjaj(.10,.42,.8,at=83.3); s.prah(14); s.kaz("UZELA JE IGLU / *I ZLATNU ŽICU,",g=.29); FX.append(("nit",81.9,2.6))
s=Q("svila",88.0,"svila",(0,0,-10),(0,-.05,-8.9),bz=2)
nit(s,[(-1.15,-.95),(-.7,-.55),(-.3,-.95),(.1,-.5),(.5,-.92),(.85,-.45),(.5,.0),(.05,-.2),(-.4,.12),(-.8,-.1),(-1.15,.2)],84.7,86.3,z=1.5,w=.02,n=56,tag="b",out=86.5)
poh=lambda **k:s.add(src="img/pohvala.png",z=1.4,**k)
poh(pos=[0,-.58],screen_height=2.0,rot_deg=-1.2,shadow={"opacity":.7,"offset":.05,"softness":.1,"distance":.3},enter={"preset":"fade","at":s.t(86.1),"duration":.9}); l=s.sjaj(.1,.62,1.9,.55,at=86.3,z=1.3,hz=.2); l["keyframes"]=[{"t":s.t(86.3),"offset":[-.2,.5],"ease":"linear"},{"t":s.len,"offset":[1.5,-.4],"ease":"inOutSine"}]
s.zavesa(.55); s.kaz("I NA CRVENOJ SVILI / IZVEZLA MU / *POHVALU.",g=.36); FX.append(("nit",84.7,1.6))
s=Q("kraj-veza",91.95,"svila",(0,-.25,-8.6),(.0,-1.02,-6.7),bz=2,tr=.7); poh(pos=[0,-.58],screen_height=2.0,rot_deg=-1.2,shadow={"opacity":.7,"offset":.05,"softness":.1,"distance":.3}); s.sjaj(.5,.72,1.6,.42,z=1.3,hz=.2); s.prah(10,z=(-3,0)); s.zavesa(1); s.zavesa(1); s.kaz("A NA SAMOM KRAJU, / *MOLBU ZA SEBE:",g=.29,tiho=True)
s=Q("stih2",96.55,"svila",(0,0,-10),(0,0,-9.0),bz=2,tr=.8); s.sjaj(.15,.3,2.0,.35,hz=.3)
def vezi(red,y,f,k="vez"):
    f=min(f,1.62/wid(red)); x=-wid(red)*f/2; o=0
    for w in red.split():
        a=take(w); i0=red.index(w,o); o=i0+len(w)
        for i,c in enumerate(w): s.rec(c,x+wid(red[:i0+i+1])*f-wid(c)*f,y,f,a+i*.05,None,k,dur=.12,pin=False,z=1.5,sh={"opacity":.7,"offset":.008,"softness":.012,"distance":.03})
vezi("UTIŠAJ",.62,.34); vezi("BURU LJUTU",.30,.29); vezi("DUŠE",-.12,.34); vezi("I TELA",-.46,.34); vezi("MOJEGA.",-.80,.34)
nit(s,[(-.82,-1.05),(-.5,-1.13),(-.2,-1.0),(.1,-1.13),(.4,-1.0),(.62,-1.12),(.84,-1.02)],92.3,95.6,z=1.5,w=.02,n=40,tag="c"); nit(s,[(-.82,1.02),(-.5,1.1),(-.2,.98),(.1,1.1),(.4,.98),(.62,1.1),(.84,1.0)],92.2,95.4,z=1.5,w=.02,n=40,tag="d"); FX.append(("nit",92.2,3.4))
# ============ 10  bura
s=Q("trideset",99.6,"bura-b",(.12,0,-10),(-.08,-.15,-8.6)); s.sjaj(.035,.57,.9); s.sjaj(.80,.41,1.0,.4,"beli",hz=.4); s.kisa(.35); s.zavesa(.3); s.kaz("PROŠLO JE VIŠE OD / *TRIDESET GODINA.",g=.30); FX.append(("bura",96.6,5.9))
s=Q("osama",102.4,"osama",(-.10,0,-10),(.05,-.3,-8.0)); s.kisa(.5); s.magla(3,-.9,.5); s.sjaj(.77,.405,1.0,.45,"beli",hz=.5); s.zavesa(.3); s.kaz("BURA SE / *NIJE STIŠALA.",f=.2,g=.30)
# ============ 11  majka
s=Q("pesnikinja",105.6,"vez-b",(.06,0,-10),(-.04,.10,-9.0),tr=.8); s.sjaj(.07,.49,1.0); s.prah(18); s.zavesa(.3); s.kaz("DANAS JE ZOVEMO / *PRVOM SRPSKOM / *PESNIKINJOM.",g=.30)
s=Q("majka",109.1,"prozor",(0,0,-10),(-.03,-.35,-7.9),tr=.9); s.lik(SED,1.05,-.32,-1.45,z=2.2); s.sjaj(.385,.545,.6); s.prah(8); s.zavesa(.3); s.kaz("A ONA JE SAMO / *BILA MAJKA",f=.2,g=.33,tiho=True); s.kaz("KOJA NIJE IMALA / *GDE DA PLAČE.",f=.19,g=.29,tiho=True)
# ============ 12  danas
s=Q("danas1",112.35,"ikonica-zora",(.1,0,-10),(-.05,-.35,-7.9),tr=.9); s.sjaj(.93,.43,.7); s.sjaj(.05,.45,2.0,.4,hz=.2); s.prah(26); s.kaz("NJENA IKONICA JE I DANAS / *U HILANDARU.",g=.31)
s=Q("danas2",115.25,"danas-b",(-.1,0,-10),(-.06,-.35,-8.2)); s.sjaj(.82,.41,1.7,.4,hz=.2); s.magla(2,-.7,.4); s.zavesa(.4); s.kaz("ŽENE NI DANAS / *NE SMEJU DA UĐU.",g=.27)
s=Q("reci",117.9,"grob-blizu",(.05,-.1,-9.4),(.13,-.32,-7.9)); s.sjaj(.115,.57,1.2,.6); s.prah(16); s.kaz("ALI NJENE REČI / *SU TAMO.",f=.19,g=.36,tiho=True); s.kaz("*KRAJ NJEGA.",g=.33,tiho=True)
s=Q("vekovi",121.1,"nebo",(0,0,-10),(.10,-.12,-8.8),tr=.9); s.sjaj(.32,.58,2.2,.45,hz=.2); s.magla(2,-.2,.4); s.zavesa(.3); s.kaz("VEĆ ŠEST I PO / *VEKOVA.",f=.2,g=.42)
nit(s,[(-1.1,-1.35),(-.7,-1.0),(-.3,-1.15),(.05,-.78),(.35,-.72),(.60,-.36)],118.1,120.6,z=4,w=.016,n=50,tag="e")
s=Q("zagrljaj",END,"zagrljaj",(0,0,-10),(-.03,-.4,-8.0),tr=1.0); s.sjaj(.80,.60,1.4,.45,hz=.25); s.prah(16); s.kaz("VEČERAS / *ZAGRLI SVOJE.",f=.2,g=.31,tiho=True); s.kaz("MALO / *DUŽE.",f=.22,g=.46,tiho=True)
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/jefimija-sirovo.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija-v3.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","gain_db":-5},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14,"duck":{"under":"vo","amount_db":-9,"release":.8}}]},
 "style":{"grain":.03,"vignette":.22,"paper_edge":None,"background":"#05070C"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False)
# --- efekti: tihi, sinteticki
sr=24000; o=np.zeros(int((END+3)*sr)); r=np.random.default_rng(1)
def sum_(d,lo,hi):
    n=int(d*sr); X=np.fft.rfft(r.normal(0,1,n)); q=np.fft.rfftfreq(n,1/sr); X*=np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/np.log((hi/lo)**.5))**2); y=np.fft.irfft(X,n); return y/np.abs(y).max()
def fx(k,t,g):
    if k in("more","bura"): d=g; u=np.arange(int(d*sr))/sr; y=sum_(d,150,900 if k=="more" else 1400)*(.55+.45*np.sin(2*np.pi*u/3.4))*np.minimum(1,np.minimum(u/.8,(d-u)/.8))*(.13 if k=="more" else .2)
    elif k=="nit": d=g; u=np.arange(int(d*sr))/sr; y=sum_(d,2500,6000)*(np.maximum(0,np.sin(2*np.pi*u/.8))**3)*.035
    elif k=="zvono": u=np.arange(int(4*sr))/sr; y=sum(np.sin(2*np.pi*q*u)*a*np.exp(-u*c) for q,a,c in((220,.5,1),(441,.3,1.4),(587,.2,2),(1180,.08,3)))*.16*g*np.minimum(1,u/.01)
    elif k=="kapija": u=np.arange(int(.9*sr))/sr; y=(np.sin(2*np.pi*(52*u+.6*(1-np.exp(-u*25))))*np.exp(-u*6)+.25*sum_(.9,120,500)*np.exp(-u*16))*.5*np.minimum(1,u/.004)
    else: u=np.arange(int(.05*sr))/sr; y=sum_(.05,3000,7000)*np.sin(np.pi*u/.05)*.045
    i=int(t*sr); y=y[:len(o)-i]; o[i:i+len(y)]+=y
for q in FX: fx(*q)
f=wave.open("audio/efekti.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(END*sr)],-1,1)*32000).astype(np.int16).tobytes())
print(END,"s",len(Z),"scena",sum(len(z.L) for z in Z),"slojeva"); json.dump([[z.id,z.a,z.b] for z in Z],open("build/scene.json","w"))
